"""
Report build pipeline — produces a structured report dict from the analytics layer.
One code path, three triggers: scheduler, Send Now button, chat command.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from sqlalchemy.orm import Session

from core.database_models import ABTest, Notification
from core.logger import get_logger
from services.analytics import (
    compare_periods,
    detect_anomalies,
    get_data_context,
    get_sales,
)

logger = get_logger(__name__)

# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

_STALE_UPLOAD_DAYS = 7


def _stale_banner(ctx: dict) -> Optional[str]:
    lu = ctx.get("last_upload_at")
    if not lu:
        return "No data has been uploaded yet. Report figures may be empty."
    try:
        ts = datetime.fromisoformat(lu.replace("Z", "+00:00"))
        age = (datetime.now(timezone.utc) - ts).days
        if age >= _STALE_UPLOAD_DAYS:
            return (
                f"Warning: the most recent data upload was {age} days ago "
                f"({ts.strftime('%Y-%m-%d')}). Figures may not reflect current trading."
            )
    except Exception:
        pass
    return None


def _safe_pct(new_val: float, old_val: float) -> Optional[float]:
    if old_val and old_val != 0:
        return round((new_val - old_val) / abs(old_val) * 100, 1)
    return None


def _arrow(pct: Optional[float]) -> str:
    if pct is None:
        return "–"
    return f"▲ {pct:+.1f}%" if pct >= 0 else f"▼ {pct:.1f}%"


# ------------------------------------------------------------------
# Main builder
# ------------------------------------------------------------------

def build_report(
    user_id: int,
    db: Session,
    start_date: str,
    end_date: str,
    sections: Optional[list[str]] = None,
    hide_financials: bool = False,
) -> dict[str, Any]:
    """
    Build a structured report dict for the given period.

    sections – list of keys to include. None / missing = all.
    Returns keys: has_data, period_start, period_end, as_of,
                  stale_data_banner, kpis, kpi_deltas, top_products,
                  bottom_products, trend_rows, inventory_alerts,
                  ab_test_highlights, anomalies, insights.
    """
    all_sections = {"kpis", "trend", "top_products", "inventory", "ab_tests", "anomalies"}
    active = set(sections) & all_sections if sections else all_sections

    ctx = get_data_context(db, user_id)
    stale_banner = _stale_banner(ctx)

    report: dict[str, Any] = {
        "has_data": ctx["total_orders"] > 0,
        "period_start": start_date,
        "period_end": end_date,
        "as_of": ctx["as_of"],
        "stale_data_banner": stale_banner,
        "kpis": None,
        "kpi_deltas": None,
        "top_products": [],
        "bottom_products": [],
        "trend_rows": [],
        "inventory_alerts": [],
        "ab_test_highlights": [],
        "anomalies": [],
        "insights": [],
    }

    if not report["has_data"]:
        return report

    # ---- KPIs -------------------------------------------------------
    if "kpis" in active:
        summary = get_sales(
            db, user_id,
            start_date=start_date, end_date=end_date,
            group_by="summary",
        )
        report["kpis"] = {
            "revenue": summary.get("revenue", 0.0),
            "profit": None if hide_financials else summary.get("profit", 0.0),
            "orders": summary.get("orders", 0),
            "units": summary.get("units_sold", 0),
        }

        # Compare prior period (A) vs current period (B) for deltas
        try:
            start_dt = datetime.strptime(start_date, "%Y-%m-%d")
            end_dt = datetime.strptime(end_date, "%Y-%m-%d")
            delta_days = max(0, (end_dt - start_dt).days)
            prior_end = (start_dt - timedelta(days=1)).strftime("%Y-%m-%d")
            prior_start = (start_dt - timedelta(days=delta_days + 1)).strftime("%Y-%m-%d")

            comp = compare_periods(
                db, user_id,
                a_start=prior_start, a_end=prior_end,
                b_start=start_date, b_end=end_date,
                include_decomposition=False,
                include_promo_breakdown=False,
            )
            deltas = comp.get("deltas", {})
            rev_pct = deltas.get("revenue", {}).get("pct_change") if comp["period_a"].get("orders", 0) > 0 else None
            prof_pct = None if hide_financials else (deltas.get("profit", {}).get("pct_change") if comp["period_a"].get("orders", 0) > 0 else None)
            ord_pct = deltas.get("orders", {}).get("pct_change") if comp["period_a"].get("orders", 0) > 0 else None
            units_pct = deltas.get("units_sold", {}).get("pct_change") if comp["period_a"].get("orders", 0) > 0 else None
            report["kpi_deltas"] = {
                "revenue_pct": rev_pct,
                "profit_pct": prof_pct,
                "orders_pct": ord_pct,
                "units_pct": units_pct,
                "revenue_arrow": _arrow(rev_pct),
                "profit_arrow": None if hide_financials else _arrow(prof_pct),
                "orders_arrow": _arrow(ord_pct),
            }
        except Exception as exc:
            logger.warning(f"build_report: could not compute KPI deltas: {exc}")

    # ---- Top / Bottom products --------------------------------------
    if "top_products" in active:
        try:
            by_product = get_sales(
                db, user_id,
                start_date=start_date, end_date=end_date,
                group_by="product",
                limit=50,
            )
            rows = [
                {
                    "product_id": r.get("key"),
                    "product_name": r.get("label"),
                    "orders": r.get("orders", 0),
                    "units": r.get("units", 0),
                    "revenue": r.get("revenue", 0.0),
                    "profit": None if hide_financials else r.get("profit", 0.0),
                }
                for r in (by_product.get("rows") or [])
            ]
            rows_sorted = sorted(rows, key=lambda r: r.get("revenue", 0), reverse=True)
            report["top_products"] = rows_sorted[:5]
            report["bottom_products"] = rows_sorted[-5:] if len(rows_sorted) > 5 else []
        except Exception as exc:
            logger.warning(f"build_report: top products failed: {exc}")

    # ---- Trend rows (last 30 days max, capped to period) -----------
    if "trend" in active:
        try:
            by_day = get_sales(
                db, user_id,
                start_date=start_date, end_date=end_date,
                group_by="day",
                limit=30,
            )
            rows = by_day.get("rows") or []
            if rows:
                max_rev = max(r.get("revenue", 0) for r in rows) or 1
                for r in rows:
                    r["bar_width"] = round(r.get("revenue", 0) / max_rev * 100, 1)
            report["trend_rows"] = rows[-30:]
        except Exception as exc:
            logger.warning(f"build_report: trend failed: {exc}")

    # ---- Inventory alerts (from Notification table) ----------------
    if "inventory" in active:
        try:
            alerts = (
                db.query(Notification)
                .filter(
                    Notification.user_id == user_id,
                    Notification.type.in_(["stockout_risk", "reorder_now"]),
                    Notification.is_read == False,
                )
                .order_by(Notification.severity.desc(), Notification.created_at.desc())
                .limit(20)
                .all()
            )
            report["inventory_alerts"] = [
                {
                    "id": a.id,
                    "type": a.type,
                    "severity": a.severity,
                    "title": a.title,
                    "message": a.message,
                    "product_id": a.product_id,
                    "extra_data": a.extra_data or {},
                }
                for a in alerts
            ]
        except Exception as exc:
            logger.warning(f"build_report: inventory alerts failed: {exc}")

    # ---- A/B test highlights ---------------------------------------
    if "ab_tests" in active:
        try:
            tests = (
                db.query(ABTest)
                .filter(
                    ABTest.user_id == user_id,
                    ABTest.status.in_(["running", "completed"]),
                )
                .order_by(ABTest.updated_at.desc())
                .limit(5)
                .all()
            )
            report["ab_test_highlights"] = [
                {
                    "id": t.id,
                    "name": t.name,
                    "product_id": t.product_id,
                    "status": t.status,
                    "winner": t.winner,
                    "variant_a_price": t.variant_a_price,
                    "variant_b_price": t.variant_b_price,
                    "target_metric": t.target_metric,
                }
                for t in tests
            ]
        except Exception as exc:
            logger.warning(f"build_report: A/B tests failed: {exc}")

    # ---- Anomalies -------------------------------------------------
    if "anomalies" in active:
        try:
            anom = detect_anomalies(db, user_id, start_date=start_date, end_date=end_date)
            report["anomalies"] = [
                {
                    "date": a.get("date"),
                    "product_id": "overall",
                    "type": a.get("direction", "anomaly"),
                    "z_score": a.get("z_score", 0),
                    "event": ", ".join(a.get("calendar_flags") or []) or ("promo" if a.get("is_promotion_day") else ""),
                }
                for a in (anom or [])
            ]
        except Exception as exc:
            logger.warning(f"build_report: anomalies failed: {exc}")

    # ---- Insights (template-based, 1-3 sentences) ------------------
    insights: list[str] = []
    try:
        kpis = report["kpis"] or {}
        deltas = report["kpi_deltas"] or {}
        rev = kpis.get("revenue", 0)
        rev_pct = deltas.get("revenue_pct")
        if rev_pct is not None:
            direction = "up" if rev_pct >= 0 else "down"
            insights.append(
                f"Revenue is {direction} {abs(rev_pct):.1f}% vs the previous period "
                f"(₹{rev:,.0f} this period)."
            )

        top = report["top_products"]
        if top:
            insights.append(
                f"Top product: {top[0].get('product_name') or top[0].get('product_id')} "
                f"with ₹{top[0].get('revenue', 0):,.0f} in revenue."
            )

        crit = [a for a in report["inventory_alerts"] if a["severity"] == "critical"]
        if crit:
            names = ", ".join(a["product_id"] for a in crit[:3])
            insights.append(
                f"⚠ {len(crit)} SKU(s) at stockout risk: {names}."
            )

        ab_winners = [t for t in report["ab_test_highlights"] if t.get("winner") and t["winner"] not in ("inconclusive", None)]
        if ab_winners:
            w = ab_winners[0]
            insights.append(
                f"A/B test '{w['name']}' concluded — Variant {w['winner']} won on {w['target_metric']}."
            )
    except Exception as exc:
        logger.warning(f"build_report: insights failed: {exc}")

    report["insights"] = insights
    return report
