# Canadian OSFI LICAT Life Insurance Capital Adequacy Engine

[![CI](https://github.com/TurkeyKai/osfi-licat-life-capital-ratio-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/TurkeyKai/osfi-licat-life-capital-ratio-engine/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-15803d.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)

> **OSFI LICAT Base Solvency Buffer (BSB), Diversification Credit, Core/Total Ratios & Local LM Studio Appointed Actuary Brief (English + 中文详解)**  
> Pure-Python implementation of Canada's **OSFI LICAT (Life Insurance Capital Adequacy Test)** solvency framework: Credit, Market, Insurance (Mortality/Longevity natural hedge $\rho = -0.25$, Morbidity, Lapse, Expense), Operational Risk, Tier-2 capping, Core Ratio ($\ge 70\%$ target) & Total Ratio ($\ge 100\%$ target), plus warm SVG reports and local **LM Studio** board memos.  
> 零第三方依赖加拿大 **OSFI LICAT 寿险偿付能力充足率测试引擎**：完整建模信用、市场、保险（含死亡率与长寿风险负相关自然对冲）及操作风险资本聚合、核心充足率与综合充足率，并支持本地 LM Studio 总精算师董事会简报。

---

## Core Ratios | 加拿大 OSFI LICAT 核心监管比率

$$\text{Total Ratio} = \frac{\text{Tier 1} + \min(\text{Tier 2}, \text{Tier 1}) + \text{Surplus Allowance} + \text{Eligible Deposits}}{\text{Base Solvency Buffer}} \ge 100\%\ (\text{Target})$$
$$\text{Core Ratio} = \frac{\text{Tier 1} + 70\%\,\text{Surplus Allowance} + 70\%\,\text{Eligible Deposits}}{\text{Base Solvency Buffer}} \ge 70\%\ (\text{Target})$$

---

## Beginner-Friendly Step-by-Step Guide (EN + 中文详解)

1. **Step 1 — Aggregate Risk Modules With Correlation Matrices (按相关系数矩阵聚合风险模块)**  
   Notice how selling both life insurance (mortality risk) and life annuities (longevity risk) earns a $\rho = -0.25$ diversification offset!
2. **Step 2 — Compare Against OSFI Supervisory Targets (对标加拿大 OSFI 监管红线)**  
   Canadian life insurers face statutory minimums of **90% Total / 55% Core**, supervisory targets of **100% / 70%**, and typical industry operating levels of **120%–140%**.
3. **Step 3 — Run CLI, SVG Report & Local LM Studio Appointed Actuary Brief (生成报告与简报)**
   ```bash
   PYTHONPATH=src python3 -m osfi_licat --tier1 690 --tier2 185 --lm-studio --report docs/sample_report.html
   PYTHONPATH=src python3 -m unittest discover -s tests -v
   ```
