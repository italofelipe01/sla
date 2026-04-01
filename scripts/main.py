from __future__ import annotations

import paths
from report_1328.pipeline import processar_relatorio_1328
from report_93.pipeline import processar_relatorio_93


def executar_1328() -> None:
    print("\n[1328] Iniciando processamento...")
    df_1328 = processar_relatorio_1328(paths.PASTA_ENTRADA_1328)
    if df_1328.empty:
        print("[1328] Nenhum dado valido processado.")
        return
    print(f"[1328] Linhas processadas: {len(df_1328)} | Arquivo consolidado exportado.")


def executar_93() -> None:
    print("\n[93] Iniciando processamento...")
    df_93 = processar_relatorio_93(paths.PASTA_ENTRADA_93)
    if df_93.empty:
        print("[93] Nenhum dado valido processado.")
        return
    print(f"[93] Linhas processadas: {len(df_93)} | Arquivo consolidado exportado.")


def main() -> None:
    paths.setup_pastas()
    executar_1328()
    executar_93()
    print("\nProcessamento concluido.")


if __name__ == "__main__":
    main()
