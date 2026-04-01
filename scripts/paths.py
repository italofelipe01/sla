from pathlib import Path

# Define o diretorio onde este arquivo (paths.py) esta: .../projeto_sla/scripts
DIRETORIO_SCRIPTS = Path(__file__).parent.resolve()

# Define a raiz do projeto subindo um nivel: .../projeto_sla
RAIZ_PROJETO = DIRETORIO_SCRIPTS.parent

# Pastas de entrada
PASTA_ENTRADA_RAIZ = RAIZ_PROJETO / "input"
PASTA_ENTRADA_1328 = PASTA_ENTRADA_RAIZ / "1328"
PASTA_ENTRADA_93 = PASTA_ENTRADA_RAIZ / "93"

# Pastas de saida
PASTA_SAIDA_RAIZ = RAIZ_PROJETO / "output"
PASTA_SAIDA_1328 = PASTA_SAIDA_RAIZ / "1328"
PASTA_SAIDA_93 = PASTA_SAIDA_RAIZ / "93"
PASTA_SAIDA_1328_CSV = PASTA_SAIDA_RAIZ / "1328" / "csv"
PASTA_SAIDA_1328_PARQUET = PASTA_SAIDA_RAIZ / "1328" / "parquet"
PASTA_SAIDA_93_CSV = PASTA_SAIDA_RAIZ / "93" / "csv"
PASTA_SAIDA_93_PARQUET = PASTA_SAIDA_RAIZ / "93" / "parquet"


def setup_pastas() -> None:
    """Cria toda a estrutura de pastas necessaria."""
    PASTA_ENTRADA_RAIZ.mkdir(parents=True, exist_ok=True)
    PASTA_ENTRADA_1328.mkdir(parents=True, exist_ok=True)
    PASTA_ENTRADA_93.mkdir(parents=True, exist_ok=True)
    PASTA_SAIDA_1328.mkdir(parents=True, exist_ok=True)
    PASTA_SAIDA_93.mkdir(parents=True, exist_ok=True)
    PASTA_SAIDA_1328_CSV.mkdir(parents=True, exist_ok=True)
    PASTA_SAIDA_1328_PARQUET.mkdir(parents=True, exist_ok=True)
    PASTA_SAIDA_93_CSV.mkdir(parents=True, exist_ok=True)
    PASTA_SAIDA_93_PARQUET.mkdir(parents=True, exist_ok=True)

    print(f"Raiz do Projeto: {RAIZ_PROJETO}")
    print(f"Entrada 1328: {PASTA_ENTRADA_1328}")
    print(f"Entrada 93: {PASTA_ENTRADA_93}")
    print(f"Saida 1328: {PASTA_SAIDA_1328}")
    print(f"Saida 93: {PASTA_SAIDA_93}")
    print(f"Saida 1328 CSV: {PASTA_SAIDA_1328_CSV}")
    print(f"Saida 1328 Parquet: {PASTA_SAIDA_1328_PARQUET}")
    print(f"Saida 93 CSV: {PASTA_SAIDA_93_CSV}")
    print(f"Saida 93 Parquet: {PASTA_SAIDA_93_PARQUET}")
