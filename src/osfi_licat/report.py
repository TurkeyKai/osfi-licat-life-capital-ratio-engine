"""Warm editorial HTML + inline SVG report for OSFI LICAT Capital Adequacy Test."""

from __future__ import annotations

from pathlib import Path

from .engine import LICATResult


def render_licat_report_html(res: LICATResult, output_path: str | Path) -> str:
    """Render standalone warm HTML/SVG LICAT capital breakdown & ratio dashboard."""
    w, h = 760, 260
    pad_l, pad_r, pad_t, pad_b = 165, 50, 34, 30
    items = list(res.module_breakdown_m.items()) + [("Base Solvency Buffer", res.base_solvency_buffer_m)]
    max_v = max(1.0, max(v for _, v in items)) * 1.12
    plot_w = w - pad_l - pad_r
    row_h = (h - pad_t - pad_b) / max(1, len(items))

    bars = []
    for i, (lbl, val) in enumerate(items):
        y = pad_t + i * row_h + 6
        bh = max(16.0, row_h - 12)
        bw = (val / max_v) * plot_w
        fill = "#7c2d12" if lbl == "Base Solvency Buffer" else "#d97706"
        bars.append(
            f'<text x="{pad_l - 8}" y="{y + bh * 0.7:.1f}" text-anchor="end" font-size="11" fill="#3d2b1f">{lbl}</text>'
            f'<rect x="{pad_l}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="4" fill="{fill}"/>'
            f'<text x="{pad_l + bw + 6:.1f}" y="{y + bh * 0.7:.1f}" font-size="11" font-weight="600" fill="#3d2b1f">${val:,.1f}M</text>'
        )

    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>OSFI LICAT Life Capital Adequacy Report</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#fffaf4;color:#3d2b1f;max-width:860px;margin:32px auto;padding:0 20px}}
.card{{background:#fffdf9;border:1px solid #efd8c2;border-radius:14px;padding:22px;margin-bottom:20px}}
h1{{color:#7c2d12;margin:0 0 6px}} .sub{{color:#7c5a44;font-size:14px}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:16px 0}}
.kpi{{background:#fff5ea;border:1px solid #f3d5b5;border-radius:10px;padding:12px}}
.kpi b{{display:block;font-size:19px;color:#9a3412}} .kpi span{{font-size:12px;color:#7c5a44}}
</style></head><body>
<div class="card">
<h1>Canadian OSFI LICAT Capital Adequacy Test</h1>
<div class="sub">Status: {res.supervisory_status} · Diversification Credit: ${res.diversification_credit_m:,.1f}M</div>
<div class="kpis">
  <div class="kpi"><span>LICAT Total Ratio</span><b>{res.total_ratio_pct:.1f}%</b></div>
  <div class="kpi"><span>LICAT Core Ratio</span><b>{res.core_ratio_pct:.1f}%</b></div>
  <div class="kpi"><span>Base Solvency Buffer</span><b>${res.base_solvency_buffer_m:,.1f}M</b></div>
  <div class="kpi"><span>Excess Over 100%</span><b>${res.excess_capital_over_target_m:+,.1f}M</b></div>
</div>
<svg viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="OSFI LICAT Risk Modules">
  <rect x="0" y="0" width="{w}" height="{h}" rx="10" fill="#fffaf3" stroke="#f0d9c2"/>
  <text x="{pad_l}" y="22" font-size="12" font-weight="700" fill="#7c2d12">OSFI LICAT Required Capital Modules &amp; Base Solvency Buffer ($M)</text>
  {''.join(bars)}
</svg>
</div></body></html>"""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    return html
