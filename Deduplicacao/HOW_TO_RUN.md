# HOW TO RUN — Deduplicação (T1)

Deduplica os artigos (periódicos e eventos completos) entre os docentes, sem classificação Qualis e sem rodar a pipeline do PPGI. Todos os comandos partem da **raiz do repositório**.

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
python Deduplicacao/scripts/deduplicar_lattes.py PPGI/DadosPPGI/curriculos resultados-deduplicacao
```

Janelas padrão: eventos 2023-2024 e periódicos 2021-2024 (mude com `--conferencia INICIO FIM` e `--periodico INICIO FIM`). Para aplicar decisões manuais, use `--overrides arquivo.csv`.

Sem o Qualis, eventos sem DOI não têm identidade de evento. Por isso este modo pode agrupar menos que a Parte 1 do PPGI, que roda Qualis e deduplicação juntos.

## 2. O que analisar

| Arquivo | O que analisar |
|---|---|
| `2024_deduplicacao_decisoes.csv` | Todos os pares comparados. Confira `AGRUPAR` com motivo **diferente** de `DOI válido idêntico` (agrupado por título: é o caso arriscado). Confira `NAO_AGRUPAR` com `score_titulo` alto (> 0.85): possível duplicata perdida. |
| `2024_deduplicacao_revisao.csv` | Pares que o sistema não conseguiu decidir. |
| `2024_publicacoes_unicas.csv` | Resultado final. `quantidade_pesquisadores > 1` = artigo em coautoria entre docentes. `conflitos_json` preenchido = docentes informaram dados diferentes. |
| `2024_publicacoes_membros.csv` | Quais docentes são donos de cada publicação única. |
| `2024_publicacoes_ocorrencias.csv` | A entrada: uma linha por artigo por docente. Use o `ocorrencia_id` dos outros arquivos para achar o artigo aqui. |

## Limpar

```bash
rm -rf resultados-deduplicacao
```
