"""Canadian OSFI LICAT (Life Insurance Capital Adequacy Test) Capital Ratio Engine."""

from .engine import (
    LICATCapitalInputs,
    LICATResult,
    LICATRiskComponents,
    compute_osfi_licat,
)
from .lm_studio import LICATActuaryMemo, generate_licat_actuary_memo
from .report import render_licat_report_html

__all__ = [
    "LICATRiskComponents",
    "LICATCapitalInputs",
    "LICATResult",
    "compute_osfi_licat",
    "LICATActuaryMemo",
    "generate_licat_actuary_memo",
    "render_licat_report_html",
]
