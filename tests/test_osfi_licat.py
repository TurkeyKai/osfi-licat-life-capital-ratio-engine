"""Unit tests for Canadian OSFI LICAT Life Capital Adequacy Engine."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from osfi_licat import (
    LICATCapitalInputs,
    LICATRiskComponents,
    compute_osfi_licat,
    generate_licat_actuary_memo,
    render_licat_report_html,
)
from osfi_licat.cli import main as cli_main


class TestOSFILICAT(unittest.TestCase):
    def test_diversification_strictly_reduces_bsb_below_undiversified(self) -> None:
        res = compute_osfi_licat(LICATRiskComponents(), LICATCapitalInputs())
        self.assertLess(res.base_solvency_buffer_m, res.undiversified_risk_m)
        self.assertGreater(res.diversification_credit_m, 100.0)

    def test_total_ratio_always_ge_core_ratio(self) -> None:
        res = compute_osfi_licat(LICATRiskComponents(), LICATCapitalInputs())
        self.assertGreater(res.total_ratio_pct, res.core_ratio_pct)

    def test_tier2_capped_at_tier1_per_osfi_rules(self) -> None:
        r_normal = compute_osfi_licat(LICATRiskComponents(), LICATCapitalInputs(tier1_capital_m=300.0, tier2_capital_m=300.0))
        r_excess = compute_osfi_licat(LICATRiskComponents(), LICATCapitalInputs(tier1_capital_m=300.0, tier2_capital_m=900.0))
        self.assertAlmostEqual(r_normal.total_ratio_pct, r_excess.total_ratio_pct, places=4)

    def test_mortality_longevity_hedge_reduces_insurance_risk(self) -> None:
        balanced = compute_osfi_licat(
            LICATRiskComponents(insurance_mortality_m=100.0, insurance_longevity_m=100.0, insurance_morbidity_m=0.0, insurance_lapse_m=0.0, insurance_expense_m=0.0),
            LICATCapitalInputs(),
        )
        # With rho=-0.25, sqrt(100^2 + 100^2 - 0.5*100*100) = 122.47 < 200
        self.assertLess(balanced.module_breakdown_m["Insurance Risk (Div)"], 130.0)

    def test_low_capital_triggers_breach_status(self) -> None:
        res = compute_osfi_licat(LICATRiskComponents(), LICATCapitalInputs(tier1_capital_m=150.0, tier2_capital_m=50.0, surplus_allowance_m=20.0))
        self.assertIn("BREACH", res.supervisory_status)

    def test_negative_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            compute_osfi_licat(LICATRiskComponents(credit_risk_m=-10.0), LICATCapitalInputs())

    def test_lm_studio_live_mock_and_offline_fallback(self) -> None:
        res = compute_osfi_licat(LICATRiskComponents(), LICATCapitalInputs())
        fake = MagicMock()
        fake.__enter__.return_value = fake
        fake.read.return_value = json.dumps(
            {"model": "qwen2.5-14b", "choices": [{"message": {"content": "LICAT Total Ratio exceeds OSFI 100% target."}}]}
        ).encode("utf-8")
        with patch("urllib.request.urlopen", return_value=fake):
            live = generate_licat_actuary_memo(res)
        self.assertEqual(live.source, "lm_studio")
        self.assertIn("LICAT", live.memo)
        with patch("urllib.request.urlopen", side_effect=OSError("offline")):
            off = generate_licat_actuary_memo(res, base_url="http://127.0.0.1:9/v1")
        self.assertEqual(off.source, "offline_fallback")
        self.assertIn("OSFI LICAT", off.memo)

    def test_report_and_cli_with_lm_studio(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "licat.html"
            with patch("urllib.request.urlopen", side_effect=OSError("offline")):
                rc = cli_main(["--lm-studio", "--report", str(out)])
            self.assertEqual(rc, 0)
            html = out.read_text(encoding="utf-8")
            self.assertIn("<svg", html)
            self.assertIn("OSFI LICAT", html)


if __name__ == "__main__":
    unittest.main()
