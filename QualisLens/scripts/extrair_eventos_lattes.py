"""Gera a entrada do QualisLens a partir de currículos Lattes (XML).

Extrai os trabalhos completos publicados em eventos e grava o CSV com as
colunas que ``python -m QualisLens`` espera: ``titulo_artigo``,
``nome_conferencia``, ``sigla_conferencia``, ``ano_publicacao`` e ``doi``.
A coluna ``docente`` é repassada sem alteração para a saída do QualisLens.

Uso, a partir da raiz do repositório:

    python QualisLens/scripts/extrair_eventos_lattes.py <dir_curriculos> <entrada.csv> [--ano-inicio 2023] [--ano-fim 2024]
    python -m QualisLens --entrada <entrada.csv> --saida <saida.csv>
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from ArquivoInterno.CurriculoXML import CurriculoXML
from ArquivoInterno.enums import NaturezaTrabalho

COLUNAS = ("docente", "titulo_artigo", "nome_conferencia", "sigla_conferencia", "ano_publicacao", "doi")


def extrair(curriculos: Path, ano_inicio: int, ano_fim: int) -> list[dict]:
    """Retorna um registro por trabalho completo em evento, por currículo."""
    xmls = sorted(Path(curriculos).glob("*.xml"))
    if not xmls:
        raise FileNotFoundError(f"nenhum XML encontrado em {curriculos}")
    linhas = []
    for xml in xmls:
        curriculo = CurriculoXML(str(xml))
        docente = curriculo.get_nome()
        for trabalho in curriculo.get_trabalho_evento(ano_inicio, ano_fim):
            if trabalho.get_natureza() is not NaturezaTrabalho.COMPLETO:
                continue
            linhas.append({
                "docente": docente,
                "titulo_artigo": trabalho.get_titulo(),
                "nome_conferencia": trabalho.get_venue(),
                # O Lattes não tem campo de sigla; o matcher a extrai do nome.
                "sigla_conferencia": "",
                "ano_publicacao": trabalho.get_ano(),
                "doi": trabalho.get_metadados().doi,
            })
    return linhas


def escrever(linhas: list[dict], saida: Path) -> None:
    saida = Path(saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    with saida.open("w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=COLUNAS)
        escritor.writeheader()
        escritor.writerows(linhas)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Gera a entrada do QualisLens a partir de currículos Lattes.")
    parser.add_argument("curriculos", type=Path, help="Diretório com os XMLs Lattes")
    parser.add_argument("saida", type=Path, help="CSV de entrada do QualisLens a gerar")
    parser.add_argument("--ano-inicio", type=int, default=2023)
    parser.add_argument("--ano-fim", type=int, default=2024)
    args = parser.parse_args(argv)

    linhas = extrair(args.curriculos, args.ano_inicio, args.ano_fim)
    escrever(linhas, args.saida)
    print(f"{len(linhas)} trabalho(s) completo(s) em eventos ({args.ano_inicio}-{args.ano_fim}) -> {args.saida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
