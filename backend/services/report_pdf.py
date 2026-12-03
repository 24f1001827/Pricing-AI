"""
fpdf2-based PDF builder for scheduled reports.
Pure Python, zero OS dependencies.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from fpdf import FPDF

# ------------------------------------------------------------------
# Colour palette
# ------------------------------------------------------------------
COL_HEADER_BG = (30, 41, 59)      # dark slate
COL_HEADER_FG = (255, 255, 255)
COL_ACCENT = (79, 70, 229)         # indigo
COL_GREEN = (22, 163, 74)
COL_RED = (220, 38, 38)
COL_WARNING = (234, 88, 12)
COL_GREY_BG = (248, 250, 252)
COL_GREY_LINE = (226, 232, 240)
COL_TEXT = (15, 23, 42)


def _latin1_safe(text: str) -> str:
    """Replace non-Latin-1 glyphs so core PDF Helvetica font never raises encoding errors."""
    replacements = {
        "\u20b9": "Rs. ",
        "\u25b2": "+",
        "\u25bc": "-",
        "\u26a0": "!",
        "\u03c3": "s",
        "\u2022": "-",
        "\u2013": "-",
        "\u2014": "--",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    return text.encode("latin-1", errors="replace").decode("latin-1")


def _fmt_money(val: float) -> str:
    return f"Rs. {val:,.0f}"


def _fmt_pct(val: float | None) -> str:
    if val is None:
        return "–"
    sign = "+" if val >= 0 else ""
    return f"{sign}{val:.1f}%"


class ReportPDF(FPDF):
    # Store period_label for header/footer
    _period_label: str = ""
    _title: str = ""

    def header(self):
        self.set_fill_color(*COL_HEADER_BG)
        self.rect(0, 0, 210, 18, "F")
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(*COL_HEADER_FG)
        self.set_y(5)
        self.cell(0, 8, self._title or "Pricing Intelligence Report", align="L")
        self.set_font("Helvetica", "", 9)
        self.set_y(5)
        self.cell(0, 8, self._period_label, align="R")
        self.set_text_color(*COL_TEXT)
        self.ln(14)

    def footer(self):
        self.set_y(-13)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(100, 116, 139)
        self.cell(0, 8, f"Page {self.page_no()} | Generated {datetime.utcnow().strftime('%Y-%m-%d %H:%M')} UTC", align="C")
        self.set_text_color(*COL_TEXT)

    # ---- helpers ---------------------------------------------------

    def section_title(self, text: str):
        self.set_font("Helvetica", "B", 10)
        self.set_fill_color(*COL_ACCENT)
        self.set_text_color(*COL_HEADER_FG)
        self.cell(0, 7, f"  {text}", fill=True, ln=True)
        self.set_text_color(*COL_TEXT)
        self.ln(2)

    def kv_line(self, label: str, value: str, bold_val: bool = False):
        self.set_font("Helvetica", "", 9)
        self.cell(60, 6, label)
        self.set_font("Helvetica", "B" if bold_val else "", 9)
        self.cell(0, 6, value, ln=True)
        self.set_font("Helvetica", "", 9)

    def table_header(self, cols: list[tuple[str, int]]):
        self.set_fill_color(*COL_GREY_BG)
        self.set_font("Helvetica", "B", 8)
        self.set_draw_color(*COL_GREY_LINE)
        for label, width in cols:
            self.cell(width, 6, label, border=1, fill=True, align="C")
        self.ln()

    def table_row(self, values: list[tuple[str, int]], fill: bool = False):
        self.set_fill_color(255, 255, 255) if not fill else self.set_fill_color(*COL_GREY_BG)
        self.set_font("Helvetica", "", 8)
        for val, width in values:
            self.cell(width, 5, _latin1_safe(str(val)), border=1, fill=fill)
        self.ln()


# ------------------------------------------------------------------
# Public builder
# ------------------------------------------------------------------

def build_pdf(report_data: dict[str, Any], period_label: str) -> bytes:
    """
    Build a PDF from the report_data dict (as returned by services.reports.build_report).
    Returns raw PDF bytes.
    """
    pdf = ReportPDF()
    pdf._period_label = period_label
    pdf._title = "Pricing Intelligence Report"
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(*COL_TEXT)

    # -- Stale data banner --
    if report_data.get("stale_data_banner"):
        pdf.set_fill_color(*COL_WARNING)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 9)
        pdf.multi_cell(0, 6, _latin1_safe(f"  !  {report_data['stale_data_banner']}"), fill=True)
        pdf.set_text_color(*COL_TEXT)
        pdf.ln(3)

    # -- No data short-circuit --
    if not report_data.get("has_data"):
        pdf.set_font("Helvetica", "I", 10)
        pdf.cell(0, 10, "No data available for this period.", ln=True)
        return bytes(pdf.output())

    # ---- KPI block -------------------------------------------------
    kpis = report_data.get("kpis") or {}
    deltas = report_data.get("kpi_deltas") or {}
    if kpis:
        pdf.section_title("Key Metrics")
        kpi_defs = [
            ("Revenue", _fmt_money(kpis.get("revenue", 0)), deltas.get("revenue_arrow", "-")),
        ]
        if kpis.get("profit") is not None:
            kpi_defs.append(("Profit", _fmt_money(kpis.get("profit", 0)), deltas.get("profit_arrow") or "-"))
        kpi_defs.extend([
            ("Orders", f"{kpis.get('orders', 0):,}", deltas.get("orders_arrow", "-")),
            ("Units Sold", f"{kpis.get('units', 0):,}", ""),
        ])
        col_w = [60, 55, 55]
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_fill_color(*COL_GREY_BG)
        for label, _, _ in [("Metric", "Value", "vs Prior Period")]:
            pdf.cell(col_w[0], 6, "Metric", border=1, fill=True, align="C")
            pdf.cell(col_w[1], 6, "Value", border=1, fill=True, align="C")
            pdf.cell(col_w[2], 6, "vs Prior Period", border=1, fill=True, align="C")
            pdf.ln()
        for i, (lbl, val, arrow) in enumerate(kpi_defs):
            fill = i % 2 == 0
            pdf.set_fill_color(*(COL_GREY_BG if fill else (255, 255, 255)))
            pdf.set_font("Helvetica", "", 8)
            pdf.cell(col_w[0], 5, lbl, border=1, fill=fill)
            pdf.set_font("Helvetica", "B", 8)
            pdf.cell(col_w[1], 5, val, border=1, fill=fill)
            pdf.set_font("Helvetica", "", 8)
            # Colour the delta
            if arrow.startswith("▲"):
                pdf.set_text_color(*COL_GREEN)
            elif arrow.startswith("▼"):
                pdf.set_text_color(*COL_RED)
            pdf.cell(col_w[2], 5, _latin1_safe(arrow), border=1, fill=fill)
            pdf.set_text_color(*COL_TEXT)
            pdf.ln()
        pdf.ln(4)

    # ---- Top products ----------------------------------------------
    top = report_data.get("top_products", [])
    if top:
        pdf.section_title("Top 5 Products by Revenue")
        cols = [("Product", 65), ("Revenue", 40), ("Units", 30), ("Profit", 40)]
        pdf.table_header(cols)
        for i, r in enumerate(top[:5]):
            pdf.table_row([
                (r.get("product_name") or r.get("product_id", "–"), 65),
                (_fmt_money(r.get("revenue", 0)), 40),
                (f"{r.get('units', 0):,}", 30),
                (_fmt_money(r["profit"]) if r.get("profit") is not None else "Restricted", 40),
            ], fill=i % 2 == 1)
        pdf.ln(4)

    # ---- Bottom products -------------------------------------------
    bottom = report_data.get("bottom_products", [])
    if bottom:
        pdf.section_title("Bottom 5 Products by Revenue")
        cols = [("Product", 65), ("Revenue", 40), ("Units", 30), ("Profit", 40)]
        pdf.table_header(cols)
        for i, r in enumerate(bottom[:5]):
            pdf.table_row([
                (r.get("product_name") or r.get("product_id", "–"), 65),
                (_fmt_money(r.get("revenue", 0)), 40),
                (f"{r.get('units', 0):,}", 30),
                (_fmt_money(r["profit"]) if r.get("profit") is not None else "Restricted", 40),
            ], fill=i % 2 == 1)
        pdf.ln(4)

    # ---- Inventory alerts ------------------------------------------
    alerts = report_data.get("inventory_alerts", [])
    if alerts:
        pdf.section_title("Inventory Alerts")
        cols = [("Product", 70), ("Type", 40), ("Severity", 30), ("Detail", 35)]
        pdf.table_header(cols)
        for i, a in enumerate(alerts[:10]):
            sev = a.get("severity", "warning")
            if sev == "critical":
                pdf.set_text_color(*COL_RED)
            elif sev == "warning":
                pdf.set_text_color(*COL_WARNING)
            detail = a.get("extra_data", {})
            doc = f"{detail.get('days_of_cover','?')}d cover" if detail else ""
            pdf.table_row([
                (a.get("product_id", "–"), 70),
                (a.get("type", "–").replace("_", " "), 40),
                (sev, 30),
                (doc, 35),
            ], fill=i % 2 == 1)
            pdf.set_text_color(*COL_TEXT)
        pdf.ln(4)

    # ---- A/B tests -------------------------------------------------
    ab_tests = report_data.get("ab_test_highlights", [])
    if ab_tests:
        pdf.section_title("A/B Test Highlights")
        cols = [("Name", 70), ("Product", 40), ("Status", 30), ("Winner", 35)]
        pdf.table_header(cols)
        for i, t in enumerate(ab_tests):
            pdf.table_row([
                (t.get("name", "–"), 70),
                (t.get("product_id", "–"), 40),
                (t.get("status", "–"), 30),
                (t.get("winner") or "–", 35),
            ], fill=i % 2 == 1)
        pdf.ln(4)

    # ---- Anomalies -------------------------------------------------
    anomalies = report_data.get("anomalies", [])
    if anomalies:
        pdf.section_title("Detected Anomalies")
        cols = [("Date", 30), ("Product", 60), ("Type", 35), ("Score", 25), ("Note", 25)]
        pdf.table_header(cols)
        for i, a in enumerate(anomalies[:8]):
            pdf.table_row([
                (a.get("date", "–"), 30),
                (a.get("product_id") or "overall", 60),
                (a.get("type", "–"), 35),
                (f"{a.get('z_score', 0):.1f}σ", 25),
                (a.get("event", "")[:18], 25),
            ], fill=i % 2 == 1)
        pdf.ln(4)

    # ---- Insights --------------------------------------------------
    insights = report_data.get("insights", [])
    if insights:
        pdf.section_title("Key Insights")
        pdf.set_font("Helvetica", "", 9)
        for ins in insights:
            pdf.set_x(pdf.l_margin + 4)
            pdf.multi_cell(pdf.epw - 4, 5, _latin1_safe(f"- {ins}"))
        pdf.ln(2)

    return bytes(pdf.output())
