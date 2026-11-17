"""Deduplica publicações de currículos Lattes (XML), sem classificação Qualis.

Executa somente a deduplicação (T1), com as mesmas funções da Parte 1 do
PPGI: lê periódicos e trabalhos completos em eventos, gera as ocorrências e
publica as publicações canônicas e as decisões. Sem o Qualis, eventos sem DOI
não têm identidade de evento; por isso o resultado pode agrupar menos que a
Parte 1.

Uso, a partir da raiz do repositório:

    python Deduplicacao/scripts/deduplicar_lattes.py <dir_curriculos> <dir_saida> [--overrides arquivo.csv]

Janelas padrão: eventos 2023-2024 e periódicos 2021-2024, as mesmas da
configuração de pontuação do PPGI.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
for caminho in (RAIZ, RAIZ / "PPGI"):
    if str(caminho) not in sys.path:
        sys.path.insert(0, str(caminho))

import pandas as pd

import PontuacaoPPGI.utils as ppgiu
from PontuacaoPPGI.PessoaPPGI import PessoaPPGI


def deduplicar(curriculos: Path, saida: Path, conferencia=(2023, 2024), periodico=(2021, 2024), overrides_path=None):
    """Gera os CSVs de deduplicação em ``saida`` e retorna o resultado."""
    xmls = sorted(Path(curriculos).glob("*.xml"))
    if not xmls:
        raise FileNotFoundError(f"nenhum XML encontrado em {curriculos}")
    saida = Path(saida)
    saida.mkdir(parents=True, exist_ok=True)
    prefixo = str(conferencia[1])

    docentes = []
    for xml in xmls:
        docente = PessoaPPGI("")
        docente.carrega_producoes_by_lattes(str(xml), conferencia[0], conferencia[1], periodico[0], periodico[1], get_nome=True)
        docentes.append(docente)

    ocorrencias = saida / f"{prefixo}_publicacoes_ocorrencias.csv"
    ppgiu.gera_publicacoes_ocorrencias_csv(ocorrencias, docentes)
    linhas = pd.read_csv(ocorrencias, dtype=str, keep_default_na=False).to_dict("records")
    for linha in linhas:
        linha["ano"] = int(linha["ano"])
        linha["sequencia"] = int(linha.get("sequencia") or 0)
    overrides = ppgiu.ler_overrides(overrides_path) if overrides_path else ()
    resultado = ppgiu.deduplicar_publicacoes(linhas, overrides=overrides)
    ppgiu.gera_deduplicacao_csvs(saida, prefixo, resultado)
    return resultado


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Deduplica publicações de currículos Lattes, sem Qualis.")
    parser.add_argument("curriculos", type=Path, help="Diretório com os XMLs Lattes")
    parser.add_argument("saida", type=Path, help="Diretório onde os CSVs serão gravados")
    parser.add_argument("--conferencia", type=int, nargs=2, default=(2023, 2024), metavar=("INICIO", "FIM"))
    parser.add_argument("--periodico", type=int, nargs=2, default=(2021, 2024), metavar=("INICIO", "FIM"))
    parser.add_argument("--overrides", type=Path, help="CSV de decisões manuais (AGRUPAR/NAO_AGRUPAR)")
    args = parser.parse_args(argv)

    resultado = deduplicar(args.curriculos, args.saida, tuple(args.conferencia), tuple(args.periodico), args.overrides)
    m = resultado.metricas
    print(f"{m['ocorrencias']} ocorrência(s) -> {m['publicacoes_unicas']} publicação(ões) única(s); "
          f"{m['revisoes']} par(es) para revisão manual. Saída: {args.saida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
