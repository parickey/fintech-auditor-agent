# Automated Financial Auditor Agent (FinTech Compliance)

This project implements the Apex Credit Solutions capstone pipeline using Python + LCEL with strict schema validation for regulated financial auditing.

## What This Implements

- Multi-format dossier ingestion (PDF, JSON, CSV)
- Deterministic compliance checks for hidden risk flags
- LCEL chain with structured output via Pydantic
- Mandatory output schema enforcement:
  - `overall_compliance_status` in `[Compliant, Non-Compliant]`
  - `findings_count` integer
  - `executive_summary` constrained to 40-320 characters
- Persistent execution log file: `langchain_demo.log`
- Batch output report in both JSON and CSV
- LangSmith tracing support using required environment variables

## Project Structure

- `run_audit.py`: Batch entrypoint
- `src/fintech_auditor_agent/models.py`: Pydantic schema definitions
- `src/fintech_auditor_agent/loaders.py`: PDF/JSON/CSV loaders
- `src/fintech_auditor_agent/rules.py`: Deterministic compliance rule engine
- `src/fintech_auditor_agent/pipeline.py`: LCEL chain construction/invocation
- `.env.example`: OpenAI + LangSmith environment template
- `requirements.txt`: Project dependencies

## Input Dataset Layout

Place dossier folders under `data/dossiers`:

```text
data/
  dossiers/
    dossier_001/
      bureau_report.pdf
      profile.json
      transactions.csv
    dossier_002/
      bureau_report.pdf
      profile.json
      transactions.csv
```

The loader reads the first PDF, first JSON, and first CSV found in each dossier folder.

## Quick Start

1. Create a virtual environment and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Configure environment variables:

```bash
cp .env.example .env
```

Fill in valid values for `OPENAI_API_KEY` and `LANGCHAIN_API_KEY`.

3. (Optional) Generate a full 100-dossier benchmark dataset:

```bash
python generate_mock_dossiers.py --count 100 --risk-rate 0.35
```

4. Run the pipeline:

```bash
python run_audit.py
```

## Outputs

After execution:

- `langchain_demo.log`: Detailed extraction and processing trace
- `outputs/structured_financial_audit_report.json`: Structured audit report
- `outputs/structured_financial_audit_report.csv`: Consolidated ledger

## LangSmith Telemetry

The required LangSmith variables are included in `.env.example`:

- `LANGCHAIN_TRACING_V2=true`
- `LANGCHAIN_ENDPOINT=https://api.smith.langchain.com`
- `LANGCHAIN_API_KEY=...`
- `LANGCHAIN_PROJECT=FinTech_Compliance_Project`

When set, traces, latency, token usage, call counts, and errors are available in LangSmith.

## Deliverable Mapping

1. Pipeline Source Code (LCEL): `run_audit.py` + `src/fintech_auditor_agent/*`
2. Infrastructure Log File: `langchain_demo.log`
3. Structured Financial Audit Report: files in `outputs/`
4. LangSmith Telemetry Dashboard: produced when env vars above are configured
