from __future__ import annotations

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from .models import AuditReport, FindingsContext


def build_audit_chain(model: str, temperature: float, max_tokens: int):
    prompt = ChatPromptTemplate.from_template(
        """
You are a financial compliance auditor operating under strict regulation.
Produce ONLY a structured response that matches this schema:
- overall_compliance_status: one of [Compliant, Non-Compliant]
- findings_count: non-negative integer
- executive_summary: 40-320 characters

Hard constraints:
- Set overall_compliance_status to {expected_status}
- Set findings_count to {findings_count}
- Executive summary must be concise, factual, and defensible for audit review.
- Do not invent data not present in context.

Context:
Dossier ID: {dossier_id}
Declared annual income: {declared_annual_income}
Estimated annual deposits from transactions: {estimated_annual_deposits}
Findings:
{findings_bullets}
""".strip()
    )

    llm = ChatOpenAI(
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
    )

    return prompt | llm.with_structured_output(AuditReport)


def invoke_audit_chain(chain, context: FindingsContext) -> AuditReport:
    findings_bullets = "\n".join(f"- {finding}" for finding in context.findings)
    if not findings_bullets:
        findings_bullets = "- No findings detected"

    report: AuditReport = chain.invoke(
        {
            "dossier_id": context.dossier_id,
            "expected_status": context.expected_status,
            "findings_count": context.findings_count,
            "declared_annual_income": context.declared_annual_income,
            "estimated_annual_deposits": context.estimated_annual_deposits,
            "findings_bullets": findings_bullets,
        }
    )

    # Enforce deterministic compliance semantics even if the model drifts.
    return report.model_copy(
        update={
            "overall_compliance_status": context.expected_status,
            "findings_count": context.findings_count,
        }
    )
