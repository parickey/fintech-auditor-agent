from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class RuleMetrics:
    declared_annual_income: float | None
    estimated_annual_deposits: float | None


def _coerce_float(value: object) -> float | None:
    try:
        if value is None:
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def _estimate_annual_deposits(transactions: pd.DataFrame) -> float | None:
    required = {"amount", "transaction_type"}
    if not required.issubset(set(transactions.columns)):
        return None

    deposits = transactions[
        transactions["transaction_type"].astype(str).str.lower().eq("deposit")
    ]

    if deposits.empty:
        return 0.0

    monthly_estimate = float(deposits["amount"].astype(float).sum())
    return monthly_estimate * 12.0


def evaluate_dossier(profile: dict, transactions: pd.DataFrame, bureau_text: str) -> tuple[list[str], RuleMetrics]:
    findings: list[str] = []

    declared_income = _coerce_float(
        profile.get("declared_annual_income")
        or profile.get("annual_income")
        or profile.get("income")
    )

    estimated_annual_deposits = _estimate_annual_deposits(transactions)

    if declared_income is None:
        findings.append("Missing declared annual income in profile JSON")

    if estimated_annual_deposits is None:
        findings.append(
            "Transactions CSV missing required columns: amount and transaction_type"
        )

    if declared_income is not None and estimated_annual_deposits is not None:
        if declared_income > 0:
            discrepancy_ratio = abs(declared_income - estimated_annual_deposits) / declared_income
            if discrepancy_ratio >= 0.35:
                findings.append(
                    "Income discrepancy risk: declared annual income diverges from annualized deposits by >=35%"
                )
        else:
            findings.append("Declared annual income is zero or invalid")

    if not bureau_text.strip():
        findings.append("Credit bureau PDF appears empty or unreadable")

    required_profile_fields = ["full_name", "country", "employment_status"]
    for field in required_profile_fields:
        if field not in profile:
            findings.append(f"Profile JSON missing required field: {field}")

    return findings, RuleMetrics(
        declared_annual_income=declared_income,
        estimated_annual_deposits=estimated_annual_deposits,
    )
