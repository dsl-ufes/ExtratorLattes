"""Testes da geração da entrada do QualisLens a partir de XMLs Lattes."""

import csv
import sys
from pathlib import Path

REPO_DIR = Path(__file__).parents[2]
sys.path.insert(0, str(REPO_DIR / "QualisLens" / "scripts"))

import extrair_eventos_lattes as extrator
from QualisLens.qualislens.main import _ler_entrada

CURRICULOS = REPO_DIR / "PPGI" / "DadosPPGI" / "curriculos"


def test_extrai_somente_trabalhos_completos_na_janela(tmp_path):
    saida = tmp_path / "entrada.csv"
    assert extrator.main([str(CURRICULOS), str(saida), "--ano-inicio", "2023", "--ano-fim", "2024"]) == 0

    with saida.open(encoding="utf-8") as arquivo:
        linhas = list(csv.DictReader(arquivo))
    assert linhas
    assert set(extrator.COLUNAS) == set(linhas[0])
    assert {int(linha["ano_publicacao"]) for linha in linhas} <= {2023, 2024}
    assert {linha["docente"] for linha in linhas} == {"Giovanni Ventorim Comarela", "Rodolfo da Silva Villaca"}


def test_saida_e_aceita_pelo_cli_do_qualislens(tmp_path):
    saida = tmp_path / "entrada.csv"
    extrator.main([str(CURRICULOS), str(saida)])
    assert len(_ler_entrada(str(saida))) > 0


def test_diretorio_sem_xml_falha(tmp_path):
    try:
        extrator.extrair(tmp_path, 2023, 2024)
    except FileNotFoundError:
        return
    raise AssertionError("esperava FileNotFoundError")
