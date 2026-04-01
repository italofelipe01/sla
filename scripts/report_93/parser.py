from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook


INVALID_BUYER_NAMES = {
    "media no periodo",
}
TOTAL_LABELS = {
    "total",
    "total geral",
}


def normalize_text(value: object) -> str:
    if value is None:
        return ""
    text = str(value).strip().lower()
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"\s+", " ", text)
    return text


def normalize_header_key(value: object) -> str:
    text = normalize_text(value)
    text = re.sub(r"\s*/\s*", "/", text)
    text = re.sub(r"[^a-z0-9/ ]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def parse_numero_br(value: object) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)) and not pd.isna(value):
        return float(value)

    s = str(value).strip()
    if not s or s.lower() in {"nan", "none", "-"}:
        return None

    s = s.replace("\xa0", "").replace(" ", "")
    s = s.replace("r$", "").replace("R$", "")
    if "." in s and "," in s:
        s = s.replace(".", "").replace(",", ".")
    elif "," in s:
        s = s.replace(",", ".")

    s = re.sub(r"[^0-9\.\-]", "", s)
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def parse_date_br(value: object) -> pd.Timestamp | pd.NaT:
    if value is None or str(value).strip() == "":
        return pd.NaT
    return pd.to_datetime(value, dayfirst=True, errors="coerce")


def sheet_to_rows(ws) -> list[list[object]]:
    rows: list[list[object]] = []
    for row in ws.iter_rows(min_row=1, max_row=ws.max_row, max_col=ws.max_column, values_only=True):
        rows.append(list(row))
    return rows


def get_cell(row: list[object], idx: int) -> object:
    if idx < 0 or idx >= len(row):
        return None
    return row[idx]


def next_non_empty_right(row: list[object], start_idx: int) -> object:
    for k in range(start_idx + 1, len(row)):
        cell = row[k]
        if cell is None:
            continue
        if str(cell).strip():
            return cell
    return None


def parse_nome_comprador(raw: object, next_cell: object) -> str:
    left = str(raw).strip() if raw is not None else ""
    right = str(next_cell).strip() if next_cell is not None else ""

    if right:
        return right
    m = re.search(r"(?i)comprador\s*/?\s*respons[aá]vel\s*[:\|]?\s*(.+)$", left)
    if m:
        return m.group(1).strip()
    if "|" in left:
        return left.split("|", 1)[1].strip()
    if ":" in left:
        return left.split(":", 1)[1].strip()
    return ""


def find_comprador_header_in_row(row: list[object]) -> tuple[str, int]:
    for idx, cell in enumerate(row):
        label = normalize_header_key(cell)
        label_compact = label.replace(" ", "")
        if label_compact.startswith("comprador/responsavel") or label_compact.startswith("compradorresponsavel"):
            nome = parse_nome_comprador(cell, next_non_empty_right(row, idx))
            return nome, idx
    return "", -1


def split_comprador_responsavel(value: object) -> tuple[str, str, str]:
    text = str(value).strip() if value is not None else ""
    if not text:
        return "", "", ""

    text = re.sub(r"(?i)^comprador/?respons[aá]vel\s*[:\|]?\s*", "", text).strip()
    parts = [p.strip() for p in text.split(" - ") if p and p.strip()]

    if len(parts) >= 3:
        usuario = parts[0]
        area = parts[-1]
        nome_usuario = " - ".join(parts[1:-1]).strip()
        return usuario, nome_usuario, area
    if len(parts) == 2:
        return parts[0], parts[1], ""
    return "", text, ""


def find_detail_header(row: list[object]) -> dict[str, int]:
    indexes: dict[str, int] = {}
    for idx, cell in enumerate(row):
        label = normalize_header_key(cell)
        label_compact = label.replace(" ", "")
        if label == "data" or label.startswith("data "):
            indexes["data"] = idx
        elif "pedido/contrato" in label or "pedidocontrato" in label_compact or label.startswith("pedido"):
            indexes["pedido_contrato"] = idx
        elif "fornecedor" in label:
            indexes["fornecedor"] = idx
        elif "valor total" in label or label_compact == "valortotal":
            indexes["valor_total"] = idx
    return indexes


def find_header_after(rows: list[list[object]], start_idx: int, max_lookahead: int = 40) -> tuple[int, dict[str, int]]:
    max_idx = min(len(rows), start_idx + max_lookahead)
    for i in range(start_idx + 1, max_idx):
        header = find_detail_header(rows[i])
        if {"data", "pedido_contrato", "valor_total"}.issubset(header.keys()):
            return i, header
    return -1, {}


def is_effectively_empty_row(row: list[object]) -> bool:
    for cell in row:
        if cell is None:
            continue
        if str(cell).strip():
            return False
    return True


def is_totalizer_row(
    row: list[object],
    idx_data: int,
    idx_pedido: int,
    idx_fornecedor: int | None,
) -> bool:
    candidates: list[object] = [get_cell(row, idx_data), get_cell(row, idx_pedido)]
    if idx_fornecedor is not None:
        candidates.append(get_cell(row, idx_fornecedor))

    for cell in candidates:
        text = normalize_text(cell)
        if text in TOTAL_LABELS:
            return True
        if text.startswith("total "):
            return True
    return False


def extract_detail_records(rows: list[list[object]]) -> list[dict[str, object]]:
    records: list[dict[str, object]] = []

    i = 0
    while i < len(rows):
        nome, _ = find_comprador_header_in_row(rows[i])
        if not nome:
            i += 1
            continue
        if normalize_text(nome) in INVALID_BUYER_NAMES:
            i += 1
            continue

        header_idx, header = find_header_after(rows, i)
        if header_idx == -1:
            i += 1
            continue

        usuario, nome_usuario, area = split_comprador_responsavel(nome)
        idx_data = header["data"]
        idx_pedido = header["pedido_contrato"]
        idx_valor = header["valor_total"]
        idx_fornecedor = header.get("fornecedor")

        empty_streak = 0
        j = header_idx + 1
        while j < len(rows):
            next_nome, _ = find_comprador_header_in_row(rows[j])
            if next_nome:
                break

            row = rows[j]
            if is_effectively_empty_row(row):
                empty_streak += 1
                if empty_streak >= 2:
                    break
                j += 1
                continue
            empty_streak = 0

            data = parse_date_br(get_cell(row, idx_data))
            pedido = get_cell(row, idx_pedido)
            pedido = str(pedido).strip() if pedido is not None else ""
            valor_total = parse_numero_br(get_cell(row, idx_valor))
            fornecedor = ""
            if idx_fornecedor is not None:
                cell_fornecedor = get_cell(row, idx_fornecedor)
                fornecedor = str(cell_fornecedor).strip() if cell_fornecedor is not None else ""

            if is_totalizer_row(row, idx_data, idx_pedido, idx_fornecedor):
                j += 1
                continue

            if pd.isna(data) and not pedido and valor_total is None:
                j += 1
                continue

            records.append(
                {
                    "usuario": usuario,
                    "nome_usuario": nome_usuario,
                    "area": area,
                    "comprador_responsavel": nome,
                    "data": data,
                    "pedido_contrato": pedido,
                    "valor_total": valor_total,
                    "fornecedor": fornecedor,
                }
            )
            j += 1

        i = j

    return records


def extrair_dataframe_detalhado(input_path: Path, sheets: list[str] | None = None) -> pd.DataFrame:
    wb = load_workbook(filename=input_path, data_only=True, read_only=True)
    sheet_names = sheets if sheets else wb.sheetnames

    all_records: list[dict[str, object]] = []
    for sheet_name in sheet_names:
        if sheet_name not in wb.sheetnames:
            continue
        ws = wb[sheet_name]
        rows = sheet_to_rows(ws)
        all_records.extend(extract_detail_records(rows))
    wb.close()

    df_final = pd.DataFrame(all_records).drop_duplicates()
    if df_final.empty:
        return df_final

    return df_final.sort_values(
        by=["usuario", "nome_usuario", "area", "data", "pedido_contrato"]
    )
