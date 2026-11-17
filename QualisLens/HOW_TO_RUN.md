# HOW TO RUN — QualisLens (T2: Qualis de eventos)

Classifica os trabalhos em eventos dos currículos Lattes no Qualis CAPES, sem rodar a pipeline do PPGI. Todos os comandos partem da **raiz do repositório**.

## 0. Ambiente (uma vez)

Precisa de **Python 3.10 ou mais novo**. O `python3` que vem com o macOS (3.9) não funciona.

```bash
python3.12 -m venv .venv          # ou: uv venv --python 3.12 .venv
source .venv/bin/activate
pip install -r requirements.txt   # com uv: uv pip install -r requirements.txt
```

## 1. Rodar

Troque `PPGI/DadosPPGI/curriculos` pela pasta com os XMLs Lattes.

```bash
python QualisLens/scripts/extrair_eventos_lattes.py PPGI/DadosPPGI/curriculos resultados-qualislens/entrada.csv
python -m QualisLens --entrada resultados-qualislens/entrada.csv --saida resultados-qualislens/saida.csv
```

O primeiro comando converte os XMLs no CSV de entrada (só trabalhos completos; padrão 2023-2024, mude com `--ano-inicio` e `--ano-fim`). O segundo classifica.

## 2. O que analisar

| Arquivo | O que analisar |
|---|---|
| `saida.csv` | `nome_conferencia` (informado) × `qualis_nome_oficial` / `qualis_sigla` / `qualis_estrato` (encontrado). `qualis_status`: `EXATO`, `AUTO_FUZZY` (confira se não é falso positivo) ou `REVISAO_MANUAL`. `qualis_score_fuzzy` e `qualis_score_margem` mostram a confiança. |
| `saida_revisao.csv` | Os casos sem decisão automática e seus candidatos. |

## Limpar

```bash
rm -rf resultados-qualislens
```
