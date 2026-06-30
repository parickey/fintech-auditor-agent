from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from pypdf import PdfReader


@dataclass(frozen=True)
class DossierPaths:
    dossier_id: str
    pdf_path: Path
    json_path: Path
    csv_path: Path


def discover_dossiers(input_dir: str) -> list[DossierPaths]:
    base = Path(input_dir)
    if not base.exists():
        return []

    dossiers: list[DossierPaths] = []

    for folder in sorted([p for p in base.iterdir() if p.is_dir()]):
        pdf_files = sorted(folder.glob("*.pdf"))
        json_files = sorted(folder.glob("*.json"))
        csv_files = sorted(folder.glob("*.csv"))

        if not pdf_files or not json_files or not csv_files:
            continue

        dossiers.append(
            DossierPaths(
                dossier_id=folder.name,
                pdf_path=pdf_files[0],
                json_path=json_files[0],
                csv_path=csv_files[0],
            )
        )

    return dossiers


def read_pdf_text(pdf_path: Path, logger: logging.Logger) -> str:
    reader = PdfReader(str(pdf_path))
    text_parts: list[str] = []

    for page in reader.pages:
        page_text = page.extract_text() or ""
        text_parts.append(page_text)

    text = "\n".join(text_parts).strip()
    logger.info("[PDF] %s chars extracted from %s", len(text), pdf_path)
    logger.debug("[PDF_SAMPLE] %s", text[:500])
    return text


def read_json_profile(json_path: Path, logger: logging.Logger) -> dict:
    data = json.loads(json_path.read_text(encoding="utf-8"))
    logger.info("[JSON] keys=%s from %s", sorted(list(data.keys())), json_path)
    logger.debug("[JSON_SAMPLE] %s", json.dumps(data, ensure_ascii=True)[:500])
    return data


def read_transactions(csv_path: Path, logger: logging.Logger) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    logger.info("[CSV] rows=%s cols=%s from %s", len(df), list(df.columns), csv_path)
    logger.debug("[CSV_SAMPLE] %s", df.head(5).to_dict(orient="records"))
    return df
