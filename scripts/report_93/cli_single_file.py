from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from report_93.parser import extrair_dataframe_detalhado


def salvar_unico(df: pd.DataFrame, csv_path: Path, parquet_path: Path) -> None:
    df_csv = df.copy()
    if "data" in df_csv.columns:
        df_csv["data"] = df_csv["data"].apply(lambda x: x.strftime("%d/%m/%Y") if pd.notna(x) else "")
    df_csv.to_csv(csv_path, index=False, sep=";", decimal=",", encoding="utf-8-sig")

    try:
        df.to_parquet(parquet_path, index=False)
    except Exception as exc:
        print(f"Aviso: nao foi possivel salvar parquet '{parquet_path.name}': {exc}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Tabula um arquivo do relatorio 93 e gera 93_resumo_completo."
    )
    parser.add_argument("--input", required=True, help="Caminho do arquivo .xlsx de entrada.")
    parser.add_argument(
        "--output-dir",
        default="output_relatorio_sienge",
        help="Pasta de saida para CSV/Parquet.",
    )
    parser.add_argument(
        "--sheet",
        action="append",
        help="Nome da aba para processar. Pode ser informado mais de uma vez. Default: todas.",
    )
    args = parser.parse_args()

    input_path = Path(args.input).expanduser().resolve()
    if not input_path.exists():
        raise FileNotFoundError(f"Arquivo nao encontrado: {input_path}")

    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    df_final = extrair_dataframe_detalhado(input_path, sheets=args.sheet)
    if df_final.empty:
        print("Aviso: nenhum registro detalhado foi identificado. Arquivo final nao foi gerado.")
        return

    stem = input_path.stem
    out_csv = output_dir / f"{stem}_resumo_completo.csv"
    out_parquet = output_dir / f"{stem}_resumo_completo.parquet"
    salvar_unico(df_final, out_csv, out_parquet)

    print(f"Entrada: {input_path}")
    print(f"Saida : {output_dir}")
    print(f"Registros extraidos: {len(df_final)} linhas")


if __name__ == "__main__":
    main()
