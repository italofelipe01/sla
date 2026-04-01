from __future__ import annotations

from pathlib import Path

import pandas as pd
from tqdm import tqdm

import paths
from common.single_export import exportar_arquivo_unico
from report_93.parser import extrair_dataframe_detalhado


def _is_template_file(path: Path) -> bool:
    nome = path.name.lower()
    if nome.startswith("~$"):
        return True
    if "template" in nome or "modelo" in nome:
        return True
    return nome == "relatorio._93.xlsx"


def listar_arquivos(pasta_93: Path) -> list[Path]:
    arquivos = sorted(pasta_93.glob("*.xlsx"))
    return [arq for arq in arquivos if not _is_template_file(arq)]


def processar_relatorio_93(pasta_93: Path) -> pd.DataFrame:
    arquivos = listar_arquivos(pasta_93)
    if not arquivos:
        return pd.DataFrame()

    lista_dfs: list[pd.DataFrame] = []
    barra = tqdm(arquivos, unit="arq", desc="93")

    for arq in barra:
        try:
            df_file = extrair_dataframe_detalhado(arq)
            if not df_file.empty:
                df_file = df_file.copy()
                df_file["Fonte_Arquivo"] = arq.name
                lista_dfs.append(df_file)
        except Exception as exc:
            tqdm.write(f"Erro 93 em {arq.name}: {exc}")

    if not lista_dfs:
        return pd.DataFrame()

    df_final = pd.concat(lista_dfs, ignore_index=True)
    subset_dedup = [col for col in df_final.columns if col != "Fonte_Arquivo"]
    if subset_dedup:
        df_final = df_final.drop_duplicates(subset=subset_dedup)
    else:
        df_final = df_final.drop_duplicates()

    if not df_final.empty:
        if "data" not in df_final.columns:
            print("[93] Coluna 'data' nao encontrada. Impossivel exportar arquivo unico.")
        else:
            exportar_arquivo_unico(
                df_final,
                csv_output_dir=paths.PASTA_SAIDA_93_CSV,
                report_name="relatorio_93",
                cols_data_csv=["data"],
            )

    return df_final
