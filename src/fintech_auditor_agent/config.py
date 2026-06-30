from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class AppConfig:
    input_dir: str = "data/dossiers"
    output_json: str = "outputs/structured_financial_audit_report.json"
    output_csv: str = "outputs/structured_financial_audit_report.csv"
    log_file: str = "langchain_demo.log"
    llm_model: str = "gpt-4.1-mini"
    llm_temperature: float = 0.0
    llm_max_tokens: int = 350


def load_config() -> AppConfig:
    load_dotenv()

    return AppConfig(
        input_dir=os.getenv("INPUT_DIR", "data/dossiers"),
        output_json=os.getenv("OUTPUT_JSON", "outputs/structured_financial_audit_report.json"),
        output_csv=os.getenv("OUTPUT_CSV", "outputs/structured_financial_audit_report.csv"),
        log_file=os.getenv("AUDIT_LOG_FILE", "langchain_demo.log"),
        llm_model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        llm_temperature=float(os.getenv("LLM_TEMPERATURE", "0.0")),
        llm_max_tokens=int(os.getenv("LLM_MAX_TOKENS", "350")),
    )


def validate_langsmith_env() -> list[str]:
    required_keys = [
        "LANGCHAIN_TRACING_V2",
        "LANGCHAIN_ENDPOINT",
        "LANGCHAIN_API_KEY",
        "LANGCHAIN_PROJECT",
    ]

    missing = [key for key in required_keys if not os.getenv(key)]
    return missing
