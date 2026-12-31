"""Zero-dependency local LM Studio OSFI LICAT Appointed Actuary Capital Memo."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass

from .engine import LICATResult


@dataclass(frozen=True)
class LICATActuaryMemo:
    """Structured OSFI LICAT Capital Board Memo from local LM Studio or offline fallback."""

    source: str
    model: str
    memo: str


def _offline_fallback(res: LICATResult) -> str:
    top_mod, top_val = max(res.module_breakdown_m.items(), key=lambda kv: kv[1])
    return (
        f"OSFI LICAT Appointed Actuary Capital Memo (Deterministic Offline Fallback) — {res.supervisory_status}\n"
        f"- Headline Ratios: Total Ratio={res.total_ratio_pct:.1f}% (OSFI Target >=100%, Min 90%) | "
        f"Core Ratio={res.core_ratio_pct:.1f}% (OSFI Target >=70%, Min 55%).\n"
        f"- Base Solvency Buffer (BSB): ${res.base_solvency_buffer_m:,.1f}M after ${res.diversification_credit_m:,.1f}M "
        f"inter-risk diversification credit; Excess Capital above 100% Target=${res.excess_capital_over_target_m:+,.1f}M.\n"
        f"- Primary Risk Driver: {top_mod} (${top_val:,.1f}M) dominates required capital.\n"
        f"- Capital Action: Maintain internal operating target >=120% Total Ratio and review mortality-longevity natural hedges under FCT."
    )


def generate_licat_actuary_memo(
    res: LICATResult,
    base_url: str = "http://localhost:1234/v1",
    model: str = "local-model",
    timeout: float = 15.0,
) -> LICATActuaryMemo:
    """Query local LM Studio for a Canadian OSFI LICAT board memo, falling back offline."""
    url = base_url.rstrip("/") + "/chat/completions"
    prompt = (
        "You are a Canadian Appointed Actuary (FCIA/FSA) summarizing an OSFI LICAT capital adequacy test. "
        "Provide 4 concise bullets covering Total/Core ratios, diversification, risk driver, and capital management:\n"
        f"Total Ratio={res.total_ratio_pct:.1f}%, Core Ratio={res.core_ratio_pct:.1f}%, Status={res.supervisory_status}\n"
        f"BSB=${res.base_solvency_buffer_m:,.1f}M, Diversification Credit=${res.diversification_credit_m:,.1f}M\n"
        f"Modules={res.module_breakdown_m}"
    )
    payload = json.dumps(
        {
            "model": model,
            "messages": [
                {"role": "system", "content": "You are a Canadian Life Insurance Appointed Actuary (FCIA)."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
            "max_tokens": 350,
        }
    ).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        content = data["choices"][0]["message"]["content"].strip()
        return LICATActuaryMemo(source="lm_studio", model=data.get("model", model), memo=content)
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError):
        return LICATActuaryMemo(source="offline_fallback", model="deterministic-fcia", memo=_offline_fallback(res))
