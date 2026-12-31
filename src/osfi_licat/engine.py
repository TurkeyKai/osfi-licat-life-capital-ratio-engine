"""Pure-Python Canadian OSFI LICAT Base Solvency Buffer, Diversification Credit, Core Ratio & Total Ratio."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class LICATRiskComponents:
    """Required capital components ($M) prior to diversification & operational risk."""

    credit_risk_m: float = 140.0
    market_interest_rate_m: float = 115.0
    market_equity_real_estate_m: float = 165.0
    insurance_mortality_m: float = 85.0
    insurance_longevity_m: float = 95.0
    insurance_morbidity_m: float = 70.0
    insurance_lapse_m: float = 110.0
    insurance_expense_m: float = 35.0
    operational_risk_m: float = 65.0


@dataclass(frozen=True)
class LICATCapitalInputs:
    """Available capital, surplus allowance & eligible deposits ($M) per OSFI LICAT Chapter 2."""

    tier1_capital_m: float = 690.0
    tier2_capital_m: float = 185.0
    surplus_allowance_m: float = 160.0       # Risk Adjustment / PfAD eligible under LICAT
    eligible_deposits_m: float = 40.0
    scalar: float = 1.0                      # OSFI scalar (1.00 post-IFRS 17 2023+ revision)


@dataclass(frozen=True)
class LICATResult:
    """Complete OSFI LICAT Capital Adequacy Test result."""

    undiversified_risk_m: float
    diversified_cmi_m: float
    diversification_credit_m: float
    base_solvency_buffer_m: float
    total_available_numerator_m: float
    core_available_numerator_m: float
    total_ratio_pct: float                   # OSFI minimum 90%, supervisory target 100%
    core_ratio_pct: float                    # OSFI minimum 55%, supervisory target 70%
    excess_capital_over_target_m: float
    supervisory_status: str
    module_breakdown_m: dict[str, float]


def compute_osfi_licat(
    risks: LICATRiskComponents,
    capital: LICATCapitalInputs,
) -> LICATResult:
    """Compute OSFI LICAT Base Solvency Buffer, Core Ratio, and Total Ratio.

    Reflects OSFI LICAT structure:
    - Market risk aggregation (rho=0.25 between IR & Equity/RE)
    - Insurance risk aggregation (negative rho=-0.25 hedge between Mortality & Longevity)
    - Cross-risk Credit + Market + Insurance aggregation (rho=0.25)
    - Base Solvency Buffer = scalar * (Diversified C+M+I + Operational Risk)
    - Total Ratio = (Tier1 + Tier2 + Surplus Allowance + Eligible Deposits) / BSB
    - Core Ratio  = (Tier1 + 0.70*Surplus Allowance + 0.70*Eligible Deposits) / BSB
    """
    vals = [
        risks.credit_risk_m, risks.market_interest_rate_m, risks.market_equity_real_estate_m,
        risks.insurance_mortality_m, risks.insurance_longevity_m, risks.insurance_morbidity_m,
        risks.insurance_lapse_m, risks.insurance_expense_m, risks.operational_risk_m,
        capital.tier1_capital_m, capital.tier2_capital_m, capital.surplus_allowance_m, capital.eligible_deposits_m,
    ]
    if any(v < 0 for v in vals) or capital.scalar <= 0:
        raise ValueError("LICAT capital and risk inputs must be non-negative and scalar > 0.")

    # 1. Market risk module (IR + Equity/RE, rho = 0.25)
    m_ir, m_eq = risks.market_interest_rate_m, risks.market_equity_real_estate_m
    market_div = math.sqrt(m_ir * m_ir + m_eq * m_eq + 2.0 * 0.25 * m_ir * m_eq)

    # 2. Insurance risk module (Mortality/Longevity natural hedge rho = -0.25; other pairs rho = 0.25)
    ins_vec = [
        risks.insurance_mortality_m,
        risks.insurance_longevity_m,
        risks.insurance_morbidity_m,
        risks.insurance_lapse_m,
        risks.insurance_expense_m,
    ]
    ins_corr = [
        [1.00, -0.25, 0.25, 0.00, 0.25],
        [-0.25, 1.00, 0.00, 0.25, 0.25],
        [0.25, 0.00, 1.00, 0.25, 0.50],
        [0.00, 0.25, 0.25, 1.00, 0.50],
        [0.25, 0.25, 0.50, 0.50, 1.00],
    ]
    ins_var = sum(ins_vec[i] * ins_corr[i][j] * ins_vec[j] for i in range(5) for j in range(5))
    ins_div = math.sqrt(max(0.0, ins_var))

    # 3. Credit + Market + Insurance cross-module aggregation (OSFI LICAT correlation matrix)
    cmi = [risks.credit_risk_m, market_div, ins_div]
    cmi_corr = [
        [1.00, 0.50, 0.25],
        [0.50, 1.00, 0.25],
        [0.25, 0.25, 1.00],
    ]
    cmi_var = sum(cmi[i] * cmi_corr[i][j] * cmi[j] for i in range(3) for j in range(3))
    cmi_div = math.sqrt(max(0.0, cmi_var))

    undiv_cmi = risks.credit_risk_m + m_ir + m_eq + sum(ins_vec)
    div_credit = max(0.0, undiv_cmi - cmi_div)
    bsb = max(1e-6, capital.scalar * (cmi_div + risks.operational_risk_m))

    # OSFI Tier 2 cannot exceed Tier 1
    eligible_t2 = min(capital.tier2_capital_m, capital.tier1_capital_m)
    tot_num = capital.tier1_capital_m + eligible_t2 + capital.surplus_allowance_m + capital.eligible_deposits_m
    core_num = capital.tier1_capital_m + 0.70 * capital.surplus_allowance_m + 0.70 * capital.eligible_deposits_m

    total_ratio = (tot_num / bsb) * 100.0
    core_ratio = (core_num / bsb) * 100.0
    excess_over_100 = tot_num - bsb

    if total_ratio >= 120.0 and core_ratio >= 85.0:
        status = "STRONG (Well Above OSFI Supervisory Targets)"
    elif total_ratio >= 100.0 and core_ratio >= 70.0:
        status = "COMPLIANT (Meets OSFI 100% Total / 70% Core Targets)"
    elif total_ratio >= 90.0 and core_ratio >= 55.0:
        status = "INTERVENTION WATCH (Between Minimum & Target)"
    else:
        status = "BREACH (Below OSFI Statutory Minimum)"

    return LICATResult(
        undiversified_risk_m=round(undiv_cmi + risks.operational_risk_m, 2),
        diversified_cmi_m=round(cmi_div, 2),
        diversification_credit_m=round(div_credit, 2),
        base_solvency_buffer_m=round(bsb, 2),
        total_available_numerator_m=round(tot_num, 2),
        core_available_numerator_m=round(core_num, 2),
        total_ratio_pct=round(total_ratio, 2),
        core_ratio_pct=round(core_ratio, 2),
        excess_capital_over_target_m=round(excess_over_100, 2),
        supervisory_status=status,
        module_breakdown_m={
            "Credit Risk": round(risks.credit_risk_m, 2),
            "Market Risk (Div)": round(market_div, 2),
            "Insurance Risk (Div)": round(ins_div, 2),
            "Operational Risk": round(risks.operational_risk_m, 2),
        },
    )
