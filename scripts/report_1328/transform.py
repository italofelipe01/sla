from __future__ import annotations

import numpy as np
import pandas as pd


def _parse_numero_br(serie: pd.Series) -> pd.Series:
    """
    Converte numeros em formato brasileiro para float.
    Exemplos aceitos: 1234,56 | 1.234,56 | 1234.56
    """
    s = serie.astype(str).str.strip()
    s = s.replace({"": np.nan, "nan": np.nan, "None": np.nan, "-": np.nan})
    s = s.str.replace(r"[\s\xa0]", "", regex=True)

    mask_both = s.str.contains(".", regex=False, na=False) & s.str.contains(",", regex=False, na=False)
    s.loc[mask_both] = s.loc[mask_both].str.replace(".", "", regex=False).str.replace(",", ".", regex=False)

    mask_comma = (~mask_both) & s.str.contains(",", regex=False, na=False)
    s.loc[mask_comma] = s.loc[mask_comma].str.replace(",", ".", regex=False)

    s = s.str.replace(r"[^0-9\.\-]", "", regex=True)
    return pd.to_numeric(s, errors="coerce")


def limpar_dataframe(df: pd.DataFrame, nome_arquivo: str) -> pd.DataFrame:
    """
    Recebe um DataFrame bruto e aplica regras de negocio do relatorio 1328.
    """
    df_tabela = df.copy()

    # Limpeza estrutural
    df_tabela = df_tabela.replace(r"^\s*$", np.nan, regex=True)
    df_tabela = df_tabela.dropna(axis=1, how="all")

    colunas_rem = [c for c in df_tabela.columns if str(c).startswith("Unnamed")]
    if colunas_rem:
        df_tabela = df_tabela.drop(columns=colunas_rem, errors="ignore")

    # Filtragem
    if not df_tabela.empty:
        col0 = df_tabela.columns[0]
        mask_total = df_tabela[col0].astype(str).str.strip() == "Total"
        if mask_total.any():
            idx = int(mask_total.idxmax())
            df_tabela = df_tabela.loc[: idx - 1].copy()

    if "Insumo" in df_tabela.columns:
        df_tabela = df_tabela.dropna(subset=["Insumo"])

    # Padronizacao
    if "Un." in df_tabela.columns:
        df_tabela["Un."] = (
            df_tabela["Un."]
            .astype(str)
            .str.strip()
            .str.replace("m²", "m2", regex=False)
            .str.replace("m³", "m3", regex=False)
        )

    cols_data = ["Data", "Dt. aut", "Dt. previsao", "Dt. atend.", "Dt. previsão"]
    for col in cols_data:
        if col in df_tabela.columns:
            df_tabela[col] = pd.to_datetime(df_tabela[col], format="%d/%m/%Y", errors="coerce")

    # Tratamento numerico
    cols_valor = ["Qt. atendida", "Qt. pendente"]
    for col in cols_valor:
        if col in df_tabela.columns:
            df_tabela[col] = _parse_numero_br(df_tabela[col])

    df_tabela["Fonte_Arquivo"] = nome_arquivo
    return df_tabela
