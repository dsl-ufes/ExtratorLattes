import importlib.util
import unittest
import tempfile
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
CURRICULOS = RAIZ / "PPGI" / "DadosPPGI" / "curriculos"


def _modulo():
    spec = importlib.util.spec_from_file_location("deduplicar_lattes", RAIZ / "Deduplicacao" / "scripts" / "deduplicar_lattes.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class DeduplicarLattesTest(unittest.TestCase):
    def test_gera_saidas_consistentes_sem_qualis(self):
        with tempfile.TemporaryDirectory() as tmp:
            saida = Path(tmp)
            self.assertEqual(_modulo().main([str(CURRICULOS), str(saida)]), 0)
            for nome in ("publicacoes_ocorrencias", "publicacoes_unicas", "publicacoes_membros", "deduplicacao_decisoes", "deduplicacao_revisao"):
                self.assertTrue((saida / f"2024_{nome}.csv").is_file(), nome)
            ocorrencias = pd.read_csv(saida / "2024_publicacoes_ocorrencias.csv", dtype=str, keep_default_na=False)
            unicas = pd.read_csv(saida / "2024_publicacoes_unicas.csv", dtype=str)
            membros = pd.read_csv(saida / "2024_publicacoes_membros.csv", dtype=str)
            self.assertGreater(len(ocorrencias), 0)
            self.assertLessEqual(len(unicas), len(ocorrencias))
            self.assertEqual(len(membros), len(ocorrencias))
            # Nenhuma classificação Qualis é feita neste modo.
            self.assertTrue((ocorrencias[ocorrencias.tipo == "Conferência"].qualis_status == "").all())

    def test_diretorio_sem_xml_falha(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                _modulo().deduplicar(Path(tmp), Path(tmp) / "saida")


if __name__ == "__main__":
    unittest.main()
