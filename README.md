# Projeto SLA - Relatorios 1328 e 93

Pipeline para processar dois tipos de relatorio SIENGE:
- `1328`: fluxo de insumos (tratamento tabular padrao).
- `93`: fluxo detalhado por comprador (data/pedido/valor total).

Os dois fluxos sao lidos, tratados, deduplicados e exportados em arquivo unico (carga total) em `CSV` e `Parquet`.
No relatorio `1328`, a coluna manual `Status` do CSV anterior e preservada no novo consolidado quando houver correspondencia exata da linha.

## Estrutura

```text
projeto_sla/
  input/
    1328/                         # XLSX do relatorio 1328
    93/                           # XLSX do relatorio 93
  output/
    1328/
      csv/
      parquet/
    93/
      csv/
      parquet/
  scripts/
    main.py                       # Orquestrador dos dois fluxos
    paths.py                      # Caminhos e criacao das pastas
    common/
      single_export.py            # Exportacao consolidada (arquivo unico + backup)
    report_1328/
      transform.py                # Limpeza e padronizacao 1328
      pipeline.py                 # Leitura + deduplicacao 1328
    report_93/
      parser.py                   # Extracao estruturada do 93
      pipeline.py                 # Leitura + deduplicacao 93
      cli_single_file.py          # CLI para tabular 1 arquivo 93
```

## Requisitos

- Python 3.10+
- Dependencias em `requirements.txt`

Instalacao:

```bash
pip install -r requirements.txt
```

## Como executar (pipeline completo)

1. Coloque os arquivos `.xlsx` do 1328 em `input/1328/`.
2. Coloque os arquivos `.xlsx` do 93 em `input/93/`.
3. Execute:

```bash
python scripts/main.py
```

## Saidas geradas

- Relatorio 1328:
  - `output/1328/csv/relatorio_1328_geral.csv`
  - `output/1328/parquet/relatorio_1328_geral.parquet`
  - Backups (quando ja existir arquivo anterior):
  - `output/1328/csv/relatorio_1328_geral_backup.csv`
  - `output/1328/parquet/relatorio_1328_geral_backup.parquet`
  - A coluna manual `Status` e reaplicada a partir do backup do CSV anterior.
- Relatorio 93:
  - `output/93/csv/relatorio_93_geral.csv`
  - `output/93/parquet/relatorio_93_geral.parquet`
  - Backups (quando ja existir arquivo anterior):
  - `output/93/csv/relatorio_93_geral_backup.csv`
  - `output/93/parquet/relatorio_93_geral_backup.parquet`

## Observacoes

- O 1328 le somente arquivos em `input/1328/`.
- O 93 le somente arquivos em `input/93/`.
- O 93 ignora linhas totalizadoras (`Total`, `Total geral`) e `Media no periodo`.
- Deduplicacao em ambos os fluxos desconsidera `Fonte_Arquivo`.
- No `1328`, a compatibilizacao do `Status` usa a linha exportada inteira como chave de pareamento, exceto a propria coluna `Status`.
