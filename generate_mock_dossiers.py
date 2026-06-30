from __future__ import annotations

import argparse
import json
import random
from pathlib import Path


def _build_pdf_bytes(text: str) -> bytes:
    content_stream = (
        "BT\n"
        "/F1 12 Tf\n"
        "20 100 Td\n"
        f"({text}) Tj\n"
        "ET\n"
    )

    objects = []
    objects.append("1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")
    objects.append("2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n")
    objects.append(
        "3 0 obj\n"
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 144] "
        "/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\n"
        "endobj\n"
    )
    objects.append(
        f"4 0 obj\n<< /Length {len(content_stream)} >>\nstream\n"
        f"{content_stream}"
        "endstream\nendobj\n"
    )
    objects.append("5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n")

    pdf = "%PDF-1.1\n"
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf.encode("latin-1")))
        pdf += obj

    xref_start = len(pdf.encode("latin-1"))
    pdf += "xref\n0 6\n"
    pdf += "0000000000 65535 f \n"
    for off in offsets[1:]:
        pdf += f"{off:010d} 00000 n \n"

    pdf += "trailer\n<< /Size 6 /Root 1 0 R >>\n"
    pdf += f"startxref\n{xref_start}\n%%EOF\n"
    return pdf.encode("latin-1")


def _write_dossier(base: Path, idx: int, risky: bool) -> None:
    dossier_dir = base / f"dossier_{idx:03d}"
    dossier_dir.mkdir(parents=True, exist_ok=True)

    declared_income = random.randint(42000, 170000)
    monthly_deposit = declared_income / 12.0

    if risky:
        monthly_deposit *= random.uniform(0.35, 0.6)

    profile = {
        "full_name": f"Client {idx:03d}",
        "country": random.choice(["US", "CA", "UK", "PT"]),
        "employment_status": random.choice(["Full-time", "Contract", "Self-employed"]),
        "declared_annual_income": round(float(declared_income), 2),
    }

    tx_rows = ["transaction_id,date,transaction_type,amount,description"]
    for month in range(1, 13):
        tx_rows.append(
            f"tx{idx}{month:02d}a,2026-{month:02d}-05,deposit,{monthly_deposit:.2f},salary"
        )
        tx_rows.append(
            f"tx{idx}{month:02d}b,2026-{month:02d}-17,payment,{random.uniform(80, 700):.2f},bills"
        )

    pdf_text = (
        "Apex Bureau Snapshot: Delinquency history not detected."
        if not risky
        else "Apex Bureau Snapshot: Elevated revolving utilization trend."
    )

    (dossier_dir / "profile.json").write_text(
        json.dumps(profile, indent=2, ensure_ascii=True),
        encoding="utf-8",
    )
    (dossier_dir / "transactions.csv").write_text("\n".join(tx_rows) + "\n", encoding="utf-8")
    (dossier_dir / "bureau_report.pdf").write_bytes(_build_pdf_bytes(pdf_text))


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic dossier dataset.")
    parser.add_argument("--count", type=int, default=100, help="Number of dossiers to generate")
    parser.add_argument(
        "--risk-rate",
        type=float,
        default=0.3,
        help="Fraction of dossiers with income/deposit discrepancy",
    )
    parser.add_argument(
        "--output-dir",
        default="data/dossiers",
        help="Output directory for dossier folders",
    )
    args = parser.parse_args()

    random.seed(42)
    base = Path(args.output_dir)
    base.mkdir(parents=True, exist_ok=True)

    for idx in range(1, args.count + 1):
        risky = random.random() < args.risk_rate
        _write_dossier(base, idx, risky)

    print(f"Generated {args.count} dossiers in {base}")


if __name__ == "__main__":
    main()
