from __future__ import annotations

from pathlib import Path

import pandas as pd
from tqdm import tqdm

import paths
from common.single_export import exportar_arquivo_unico
from report_1328.transform import limpar_dataframe


def listar_arquivos(pasta_1328: Path) -> list[Path]:
    return sorted(pasta_1328.glob("*.xlsx"))


def processar_relatorio_1328(pasta_1328: Path) -> pd.DataFrame:
    arquivos = listar_arquivos(pasta_1328)
    if not arquivos:
        return pd.DataFrame()

    lista_dfs: list[pd.DataFrame] = []
    barra = tqdm(arquivos, unit="arq", desc="1328")

    for arq in barra:
        try:
            df_bruto = pd.read_excel(arq, skiprows=4)
            df_limpo = limpar_dataframe(df_bruto, arq.name)
            if not df_limpo.empty:
                lista_dfs.append(df_limpo)
        except Exception as exc:
            tqdm.write(f"Erro 1328 em {arq.name}: {exc}")

    if not lista_dfs:
        return pd.DataFrame()

    df_final = pd.concat(lista_dfs, ignore_index=True)
    subset_dedup = [col for col in df_final.columns if col != "Fonte_Arquivo"]
    if subset_dedup:
        df_final = df_final.drop_duplicates(subset=subset_dedup)
    else:
        df_final = df_final.drop_duplicates()

    if not df_final.empty:
        if "Data" not in df_final.columns:
            print("[1328] Coluna 'Data' nao encontrada. Impossivel exportar arquivo unico.")
        else:
            exportar_arquivo_unico(
                df_final,
                csv_output_dir=paths.PASTA_SAIDA_1328_CSV,
                parquet_output_dir=paths.PASTA_SAIDA_1328_PARQUET,
                report_name="relatorio_1328",
                cols_data_csv=["Data", "Dt. aut", "Dt. previsao", "Dt. previsão", "Dt. atend."],
                manual_columns=["Status"],
            )

    return df_final
