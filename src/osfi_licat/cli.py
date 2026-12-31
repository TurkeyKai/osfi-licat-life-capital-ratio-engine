"""CLI entrypoint for OSFI LICAT Life Capital Adequacy Engine."""

from __future__ import annotations

import argparse
from typing import Sequence

from .engine import LICATCapitalInputs, LICATRiskComponents, compute_osfi_licat
from .lm_studio import generate_licat_actuary_memo
from .report import render_licat_report_html


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="osfi-licat", description="Canadian OSFI LICAT Life Capital Ratio Engine.")
    parser.add_argument("--tier1", type=float, default=690.0)
    parser.add_argument("--tier2", type=float, default=185.0)
    parser.add_argument("--report", default=None)
    parser.add_argument("--lm-studio", action="store_true")
    parser.add_argument("--lm-studio-url", default="http://localhost:1234/v1")
    parser.add_argument("--model", default="local-model")
    args = parser.parse_args(argv)

    res = compute_osfi_licat(LICATRiskComponents(), LICATCapitalInputs(tier1_capital_m=args.tier1, tier2_capital_m=args.tier2))
    print(
        f"OSFI LICAT: Total={res.total_ratio_pct:.1f}%, Core={res.core_ratio_pct:.1f}%, "
        f"BSB=${res.base_solvency_buffer_m:,.1f}M, DivCredit=${res.diversification_credit_m:,.1f}M"
    )
    if args.lm_studio:
        memo = generate_licat_actuary_memo(res, base_url=args.lm_studio_url, model=args.model)
        print(f"\n[{memo.source} | {memo.model}]\n{memo.memo}")
    if args.report:
        render_licat_report_html(res, args.report)
    return 0
