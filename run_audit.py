from __future__ import annotations

import json
import logging
from pathlib import Path

import pandas as pd

from src.fintech_auditor_agent.config import load_config, validate_langsmith_env
from src.fintech_auditor_agent.loaders import (
    discover_dossiers,
    read_json_profile,
    read_pdf_text,
    read_transactions,
)
from src.fintech_auditor_agent.models import FindingsContext
from src.fintech_auditor_agent.pipeline import build_audit_chain, invoke_audit_chain
from src.fintech_auditor_agent.rules import evaluate_dossier


def _setup_logging(log_file: str) -> logging.Logger:
    logger = logging.getLogger("fintech_auditor_agent")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    file_handler = logging.FileHandler(log_file)
    file_handler.setFormatter(formatter)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)
    return logger


def main() -> None:
    config = load_config()
    Path(config.output_json).parent.mkdir(parents=True, exist_ok=True)

    logger = _setup_logging(config.log_file)

    missing_langsmith = validate_langsmith_env()
    if missing_langsmith:
        logger.warning(
            "Missing LangSmith environment variables: %s",
            ", ".join(missing_langsmith),
        )

    dossiers = discover_dossiers(config.input_dir)
    if not dossiers:
        logger.warning("No dossier folders found in %s", config.input_dir)
        return

    chain = build_audit_chain(
        model=config.llm_model,
        temperature=config.llm_temperature,
        max_tokens=config.llm_max_tokens,
    )

    output_rows: list[dict] = []

    for dossier in dossiers:
        logger.info("Processing dossier: %s", dossier.dossier_id)

        bureau_text = read_pdf_text(dossier.pdf_path, logger)
        profile = read_json_profile(dossier.json_path, logger)
        transactions = read_transactions(dossier.csv_path, logger)

        findings, metrics = evaluate_dossier(profile, transactions, bureau_text)
        findings_count = len(findings)
        status = "Non-Compliant" if findings_count > 0 else "Compliant"

        context = FindingsContext(
            dossier_id=dossier.dossier_id,
            findings=findings,
            findings_count=findings_count,
            expected_status=status,
            declared_annual_income=metrics.declared_annual_income,
            estimated_annual_deposits=metrics.estimated_annual_deposits,
        )

        report = invoke_audit_chain(chain, context)

        output_row = {
            "dossier_id": dossier.dossier_id,
            "overall_compliance_status": report.overall_compliance_status,
            "findings_count": report.findings_count,
            "executive_summary": report.executive_summary,
            "findings": findings,
            "declared_annual_income": metrics.declared_annual_income,
            "estimated_annual_deposits": metrics.estimated_annual_deposits,
        }
        output_rows.append(output_row)

        logger.info(
            "Dossier %s completed with status=%s findings=%s",
            dossier.dossier_id,
            report.overall_compliance_status,
            report.findings_count,
        )

    Path(config.output_json).write_text(
        json.dumps(output_rows, indent=2, ensure_ascii=True), encoding="utf-8"
    )

    pd.DataFrame(output_rows).drop(columns=["findings"]).to_csv(
        config.output_csv,
        index=False,
    )

    logger.info("Structured report JSON written to %s", config.output_json)
    logger.info("Structured report CSV written to %s", config.output_csv)


if __name__ == "__main__":
    main()
