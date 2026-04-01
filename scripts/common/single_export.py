from __future__ import annotations

from pathlib import Path
import shutil

import pandas as pd
import numpy as np


def _format_date_columns_br(df: pd.DataFrame, cols_data: list[str]) -> pd.DataFrame:
    df_out = df.copy()
    for col in cols_data:
        if col in df_out.columns:
            df_out[col] = df_out[col].apply(lambda x: x.strftime("%d/%m/%Y") if pd.notna(x) else "")
    return df_out


def _safe_parquet_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df_out = df.copy()
    for col in df_out.columns:
        if df_out[col].dtype == "object":
            df_out[col] = df_out[col].astype(str)
    return df_out


def _backup_if_exists(path: Path) -> Path | None:
    if not path.exists():
        return None
    backup_path = path.with_name(f"{path.stem}_backup{path.suffix}")
    shutil.copy2(path, backup_path)
    return backup_path


def _parse_numero_br(serie: pd.Series) -> pd.Series:
    s = serie.astype(str).str.strip()
    s = s.replace({"": np.nan, "nan": np.nan, "None": np.nan, "<NA>": np.nan, "-": np.nan})
    s = s.str.replace(r"[\s\xa0]", "", regex=True)

    mask_both = s.str.contains(".", regex=False, na=False) & s.str.contains(",", regex=False, na=False)
    s.loc[mask_both] = s.loc[mask_both].str.replace(".", "", regex=False).str.replace(",", ".", regex=False)

    mask_comma = (~mask_both) & s.str.contains(",", regex=False, na=False)
    s.loc[mask_comma] = s.loc[mask_comma].str.replace(",", ".", regex=False)

    s = s.str.replace(r"[^0-9\.\-]", "", regex=True)
    return pd.to_numeric(s, errors="coerce")


def _normalizar_colunas_chave(
    df: pd.DataFrame,
    key_columns: list[str],
    cols_data_csv: list[str],
    referencia: pd.DataFrame | None = None,
) -> pd.DataFrame:
    df_norm = df.copy()

    for col in key_columns:
        if col not in df_norm.columns:
            continue

        serie = df_norm[col]
        ref_serie = referencia[col] if referencia is not None and col in referencia.columns else None

        is_date_col = col in cols_data_csv
        if not is_date_col and ref_serie is not None:
            is_date_col = pd.api.types.is_datetime64_any_dtype(ref_serie)

        if is_date_col:
            df_norm[col] = pd.to_datetime(serie, dayfirst=True, errors="coerce")
            continue

        is_numeric_col = pd.api.types.is_numeric_dtype(serie)
        if not is_numeric_col and ref_serie is not None:
            is_numeric_col = pd.api.types.is_numeric_dtype(ref_serie)

        if is_numeric_col:
            df_norm[col] = _parse_numero_br(serie)
            continue

        df_norm[col] = serie.fillna("").astype(str).str.strip()

    return df_norm


def _reaplicar_colunas_manuais(
    df: pd.DataFrame,
    source_csv_path: Path | None,
    manual_columns: list[str],
    cols_data_csv: list[str],
    key_columns: list[str] | None = None,
) -> pd.DataFrame:
    if not manual_columns:
        return df

    df_out = df.copy()
    base_columns = [col for col in df_out.columns if col not in manual_columns]
    key_columns = key_columns or base_columns.copy()

    for col in manual_columns:
        if col not in df_out.columns:
            df_out[col] = ""

    if source_csv_path is None or not source_csv_path.exists():
        return df_out[base_columns + manual_columns]

    df_antigo = pd.read_csv(
        source_csv_path,
        sep=";",
        encoding="utf-8-sig",
        dtype=str,
        keep_default_na=False,
    )

    required_columns = key_columns + manual_columns
    if any(col not in df_antigo.columns for col in required_columns):
        return df_out[base_columns + manual_columns]

    df_atual_norm = _normalizar_colunas_chave(df_out[key_columns], key_columns, cols_data_csv)
    df_antigo_norm = _normalizar_colunas_chave(
        df_antigo[required_columns],
        key_columns,
        cols_data_csv,
        referencia=df_out[key_columns],
    )

    df_manual = df_antigo_norm[key_columns].copy()
    for col in manual_columns:
        df_manual[col] = df_antigo[col].fillna("").astype(str).str.strip()

    df_manual = df_manual.drop_duplicates(subset=key_columns, keep="last")
    df_mesclado = df_atual_norm.merge(df_manual, on=key_columns, how="left")

    for col in manual_columns:
        df_out[col] = df_mesclado[col].fillna("")

    return df_out[base_columns + manual_columns]


def exportar_arquivo_unico(
    df: pd.DataFrame,
    csv_output_dir: Path,
    parquet_output_dir: Path,
    report_name: str,
    cols_data_csv: list[str] | None = None,
    manual_columns: list[str] | None = None,
    key_columns: list[str] | None = None,
) -> None:
    """
    Exporta um DataFrame consolidado (CSV e Parquet) com backup do arquivo anterior.
    """
    csv_output_dir.mkdir(parents=True, exist_ok=True)
    parquet_output_dir.mkdir(parents=True, exist_ok=True)
    cols_data_csv = cols_data_csv or []
    manual_columns = manual_columns or []

    csv_path = csv_output_dir / f"{report_name}_geral.csv"
    parquet_path = parquet_output_dir / f"{report_name}_geral.parquet"

    csv_backup_path = _backup_if_exists(csv_path)
    _backup_if_exists(parquet_path)

    df_export = _reaplicar_colunas_manuais(
        df,
        source_csv_path=csv_backup_path,
        manual_columns=manual_columns,
        cols_data_csv=cols_data_csv,
        key_columns=key_columns,
    )

    _format_date_columns_br(df_export, cols_data_csv).to_csv(
        csv_path,
        index=False,
        sep=";",
        decimal=",",
        encoding="utf-8-sig",
    )
    _safe_parquet_dataframe(df_export).to_parquet(parquet_path, index=False)
