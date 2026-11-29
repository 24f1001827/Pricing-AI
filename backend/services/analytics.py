from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

import numpy as np
from sqlalchemy import case, func, or_
from sqlalchemy.orm import Session

from core.database_models import (
    BusinessCalendar,
    DailyEvaluation,
    Order,
    OrderLineItem,
    Product,
)


def _today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def get_data_context(db: Session, user_id: int) -> dict[str, Any]:
    """Return workspace date coverage, order count, product count, and latest upload timestamp."""
    agg = (
        db.query(
            func.count(Order.id),
            func.min(Order.date),
            func.max(Order.date),
            func.max(Order.created_at),
        )
        .filter(Order.user_id == user_id)
        .one()
    )
    total_orders, first_date, last_date, last_upload = agg
    total_products = db.query(func.count(Product.id)).filter(Product.user_id == user_id).scalar() or 0
    return {
        "as_of": _today_str(),
        "total_orders": int(total_orders or 0),
        "total_products": int(total_products),
        "data_range": {"start": first_date, "end": last_date} if first_date and last_date else None,
        "last_upload_at": last_upload.isoformat() if last_upload else None,
    }


def make_envelope(
    data: Any,
    db: Session,
    user_id: int,
    filters: Optional[dict] = None,
    range_has_data: Optional[bool] = None,
) -> dict[str, Any]:
    ctx = get_data_context(db, user_id)
    if range_has_data is None:
        range_has_data = bool(data)
    return {
        "as_of": ctx["as_of"],
        "data_range": ctx["data_range"],
        "last_upload_at": ctx["last_upload_at"],
        "filters": filters or {},
        "range_has_data": range_has_data,
        "data": data,
    }


def find_product(db: Session, user_id: int, query: str = "", limit: int = 20) -> list[dict[str, Any]]:
    """Resolve a product name, SKU, or category to matching Product records."""
    q = db.query(Product).filter(Product.user_id == user_id)
    term = (query or "").strip()
    if term:
        pattern = f"%{term}%"
        q = q.filter(
            or_(
                Product.product_id.ilike(pattern),
                Product.product_name.ilike(pattern),
                Product.category.ilike(pattern),
            )
        )
    rows = q.order_by(Product.product_id.asc()).limit(max(1, min(limit, 50))).all()
    results = []
    for p in rows:
        margin_pct = None
        if p.base_price and p.cost is not None and p.base_price > 0:
            margin_pct = round(((p.base_price - p.cost) / p.base_price) * 100, 1)
        results.append({
            "product_id": p.product_id,
            "product_name": p.product_name,
            "category": p.category,
            "base_price": p.base_price,
            "cost": p.cost,
            "margin_pct": margin_pct,
            "min_price": p.min_price,
            "max_price": p.max_price,
            "stock_on_hand": p.stock_on_hand,
            "lead_time_days": p.lead_time_days,
            "service_level": p.service_level,
        })
    return results


def get_sales(
    db: Session,
    user_id: int,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    group_by: str = "summary",
    product_id: Optional[str] = None,
    channel: Optional[str] = None,
    limit: int = 30,
) -> dict[str, Any]:
    """SQL-aggregated sales metrics supporting summary, day, week, month, product, category, or channel."""
    unit_cost_expr = func.coalesce(OrderLineItem.unit_cost, Product.cost, 0.0)
    rev_expr = OrderLineItem.quantity * OrderLineItem.unit_price
    cost_expr = OrderLineItem.quantity * unit_cost_expr

    base = (
        db.query(OrderLineItem)
        .join(Order, Order.order_id == OrderLineItem.order_id)
        .outerjoin(
            Product,
            (Product.user_id == OrderLineItem.user_id) & (Product.product_id == OrderLineItem.product_id),
        )
        .filter(OrderLineItem.user_id == user_id)
    )
    if start_date:
        base = base.filter(Order.date >= start_date)
    if end_date:
        base = base.filter(Order.date <= end_date)
    if product_id:
        base = base.filter(OrderLineItem.product_id == product_id)
    if channel:
        base = base.filter(func.lower(Order.channel) == channel.strip().lower())

    gb = (group_by or "summary").lower()

    if gb == "summary":
        row = base.with_entities(
            func.count(func.distinct(Order.order_id)).label("orders"),
            func.coalesce(func.sum(OrderLineItem.quantity), 0).label("units"),
            func.coalesce(func.sum(rev_expr), 0.0).label("revenue"),
            func.coalesce(func.sum(cost_expr), 0.0).label("cost"),
            func.count(
                func.distinct(case((Order.is_promotion == True, Order.order_id), else_=None))
            ).label("promo_orders"),
        ).one()
        orders = int(row.orders or 0)
        units = int(row.units or 0)
        rev = float(row.revenue or 0.0)
        cost = float(row.cost or 0.0)
        profit = rev - cost
        return {
            "group_by": "summary",
            "orders": orders,
            "units_sold": units,
            "revenue": round(rev, 2),
            "profit": round(profit, 2),
            "margin_pct": round((profit / rev) * 100, 1) if rev > 0 else 0.0,
            "avg_order_value": round(rev / orders, 2) if orders > 0 else 0.0,
            "avg_unit_price": round(rev / units, 2) if units > 0 else 0.0,
            "promo_order_share_pct": round((int(row.promo_orders or 0) / orders) * 100, 1) if orders > 0 else 0.0,
        }

    if gb in ("day", "week", "month"):
        rows = (
            base.with_entities(
                Order.date.label("date"),
                func.count(func.distinct(Order.order_id)).label("orders"),
                func.coalesce(func.sum(OrderLineItem.quantity), 0).label("units"),
                func.coalesce(func.sum(rev_expr), 0.0).label("revenue"),
                func.coalesce(func.sum(cost_expr), 0.0).label("cost"),
            )
            .group_by(Order.date)
            .order_by(Order.date.asc())
            .all()
        )
        if not rows:
            return {"group_by": gb, "rows": []}

        if gb == "day":
            out = []
            for r in rows[-limit:]:
                rev = float(r.revenue or 0.0)
                prof = rev - float(r.cost or 0.0)
                units = int(r.units or 0)
                out.append({
                    "period": r.date,
                    "orders": int(r.orders or 0),
                    "units": units,
                    "revenue": round(rev, 2),
                    "profit": round(prof, 2),
                    "avg_price": round(rev / units, 2) if units > 0 else 0.0,
                })
            return {"group_by": "day", "rows": out}

        buckets: dict[str, dict[str, Any]] = {}
        for r in rows:
            dt = datetime.strptime(r.date, "%Y-%m-%d")
            key = f"{dt.isocalendar().year}-W{dt.isocalendar().week:02d}" if gb == "week" else dt.strftime("%Y-%m")
            if key not in buckets:
                buckets[key] = {"period": key, "orders": 0, "units": 0, "revenue": 0.0, "cost": 0.0}
            buckets[key]["orders"] += int(r.orders or 0)
            buckets[key]["units"] += int(r.units or 0)
            buckets[key]["revenue"] += float(r.revenue or 0.0)
            buckets[key]["cost"] += float(r.cost or 0.0)

        out = []
        for key in sorted(buckets.keys())[-limit:]:
            b = buckets[key]
            rev = b["revenue"]
            prof = rev - b["cost"]
            units = b["units"]
            out.append({
                "period": key,
                "orders": b["orders"],
                "units": units,
                "revenue": round(rev, 2),
                "profit": round(prof, 2),
                "avg_price": round(rev / units, 2) if units > 0 else 0.0,
            })
        return {"group_by": gb, "rows": out}

    # product, category, or channel
    if gb == "product":
        group_cols = [OrderLineItem.product_id.label("key"), func.coalesce(Product.product_name, OrderLineItem.product_id).label("label")]
    elif gb == "category":
        group_cols = [func.coalesce(Product.category, "Uncategorized").label("key"), func.coalesce(Product.category, "Uncategorized").label("label")]
    else:
        group_cols = [func.coalesce(Order.channel, "unspecified").label("key"), func.coalesce(Order.channel, "unspecified").label("label")]

    rows = (
        base.with_entities(
            *group_cols,
            func.count(func.distinct(Order.order_id)).label("orders"),
            func.coalesce(func.sum(OrderLineItem.quantity), 0).label("units"),
            func.coalesce(func.sum(rev_expr), 0.0).label("revenue"),
            func.coalesce(func.sum(cost_expr), 0.0).label("cost"),
        )
        .group_by(*[c.element for c in group_cols])
        .order_by(func.sum(rev_expr).desc())
        .limit(max(1, min(limit, 50)))
        .all()
    )
    out = []
    for r in rows:
        rev = float(r.revenue or 0.0)
        prof = rev - float(r.cost or 0.0)
        units = int(r.units or 0)
        out.append({
            "key": r.key,
            "label": r.label,
            "orders": int(r.orders or 0),
            "units": units,
            "revenue": round(rev, 2),
            "profit": round(prof, 2),
            "margin_pct": round((prof / rev) * 100, 1) if rev > 0 else 0.0,
            "avg_price": round(rev / units, 2) if units > 0 else 0.0,
        })
    return {"group_by": gb, "rows": out}


def compare_periods(
    db: Session,
    user_id: int,
    a_start: str,
    a_end: str,
    b_start: str,
    b_end: str,
    product_id: Optional[str] = None,
    include_decomposition: bool = True,
    include_promo_breakdown: bool = True,
) -> dict[str, Any]:
    """Compare Period A (baseline) vs Period B (current) with optional Price/Volume/Mix & Promo breakdowns."""
    sum_a = get_sales(db, user_id, a_start, a_end, group_by="summary", product_id=product_id)
    sum_b = get_sales(db, user_id, b_start, b_end, group_by="summary", product_id=product_id)

    def _delta(va: float, vb: float) -> dict[str, float]:
        diff = vb - va
        pct = round((diff / va) * 100, 2) if va else (100.0 if vb > 0 else 0.0)
        return {"a": round(va, 2), "b": round(vb, 2), "delta": round(diff, 2), "pct_change": pct}

    result: dict[str, Any] = {
        "period_a": {"start": a_start, "end": a_end, **sum_a},
        "period_b": {"start": b_start, "end": b_end, **sum_b},
        "deltas": {
            "revenue": _delta(sum_a["revenue"], sum_b["revenue"]),
            "profit": _delta(sum_a["profit"], sum_b["profit"]),
            "units_sold": _delta(sum_a["units_sold"], sum_b["units_sold"]),
            "orders": _delta(sum_a["orders"], sum_b["orders"]),
            "avg_unit_price": _delta(sum_a["avg_unit_price"], sum_b["avg_unit_price"]),
        },
    }

    if include_decomposition:
        prods_a = {r["key"]: r for r in get_sales(db, user_id, a_start, a_end, group_by="product", product_id=product_id, limit=50)["rows"]}
        prods_b = {r["key"]: r for r in get_sales(db, user_id, b_start, b_end, group_by="product", product_id=product_id, limit=50)["rows"]}

        price_effect = 0.0
        volume_effect = 0.0
        mix_effect = 0.0
        sku_drivers = []

        for sku in sorted(set(prods_a.keys()) | set(prods_b.keys())):
            pa = prods_a.get(sku)
            pb = prods_b.get(sku)
            if pa and pb:
                vol_eff = (pb["units"] - pa["units"]) * pa["avg_price"]
                prc_eff = (pb["avg_price"] - pa["avg_price"]) * pb["units"]
                mix_eff = 0.0
                price_effect += prc_eff
                volume_effect += vol_eff
                total_eff = pb["revenue"] - pa["revenue"]
            elif pb and not pa:
                vol_eff = 0.0
                prc_eff = 0.0
                mix_eff = pb["revenue"]
                mix_effect += mix_eff
                total_eff = mix_eff
            else:
                vol_eff = 0.0
                prc_eff = 0.0
                mix_eff = -pa["revenue"]
                mix_effect += mix_eff
                total_eff = mix_eff

            sku_drivers.append({
                "product_id": sku,
                "label": (pb or pa)["label"],
                "revenue_delta": round(total_eff, 2),
                "price_effect": round(prc_eff, 2),
                "volume_effect": round(vol_eff, 2),
                "mix_effect": round(mix_eff, 2),
            })

        sku_drivers.sort(key=lambda x: abs(x["revenue_delta"]), reverse=True)
        result["revenue_decomposition"] = {
            "price_effect": round(price_effect, 2),
            "volume_effect": round(volume_effect, 2),
            "mix_effect": round(mix_effect, 2),
            "total_revenue_delta": round(sum_b["revenue"] - sum_a["revenue"], 2),
            "top_sku_drivers": sku_drivers[:8],
        }

    if include_promo_breakdown:
        def _promo_split(s_date: str, e_date: str) -> dict[str, Any]:
            q = (
                db.query(
                    Order.is_promotion.label("is_promo"),
                    func.count(func.distinct(Order.order_id)).label("orders"),
                    func.coalesce(func.sum(OrderLineItem.quantity), 0).label("units"),
                    func.coalesce(func.sum(OrderLineItem.quantity * OrderLineItem.unit_price), 0.0).label("revenue"),
                )
                .join(Order, Order.order_id == OrderLineItem.order_id)
                .filter(OrderLineItem.user_id == user_id, Order.date >= s_date, Order.date <= e_date)
            )
            if product_id:
                q = q.filter(OrderLineItem.product_id == product_id)
            split = {"promo": {"orders": 0, "units": 0, "revenue": 0.0}, "regular": {"orders": 0, "units": 0, "revenue": 0.0}}
            for r in q.group_by(Order.is_promotion).all():
                key = "promo" if r.is_promo else "regular"
                split[key] = {"orders": int(r.orders or 0), "units": int(r.units or 0), "revenue": round(float(r.revenue or 0.0), 2)}
            return split

        result["promo_breakdown"] = {
            "period_a": _promo_split(a_start, a_end),
            "period_b": _promo_split(b_start, b_end),
        }

    return result


def detect_anomalies(
    db: Session,
    user_id: int,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    product_id: Optional[str] = None,
    z_threshold: float = 1.8,
) -> list[dict[str, Any]]:
    """Detect daily revenue/unit spikes & drops and cross-check against calendar events & promotions."""
    daily = get_sales(db, user_id, start_date, end_date, group_by="day", product_id=product_id, limit=365)["rows"]
    if len(daily) < 5:
        return []

    revs = np.array([d["revenue"] for d in daily], dtype=float)
    mean_rev = float(np.mean(revs))
    std_rev = float(np.std(revs))
    if std_rev <= 1e-6:
        return []

    cal_map = {
        c.date: c
        for c in db.query(BusinessCalendar).filter(BusinessCalendar.user_id == user_id).all()
    }
    promo_dates = {
        r[0]
        for r in db.query(Order.date)
        .filter(Order.user_id == user_id, Order.is_promotion == True)
        .distinct()
        .all()
    }

    anomalies = []
    for d in daily:
        z = (d["revenue"] - mean_rev) / std_rev
        if abs(z) >= z_threshold:
            cal = cal_map.get(d["period"])
            cal_flags = []
            if cal:
                if cal.is_closed:
                    cal_flags.append("closed")
                if cal.is_holiday:
                    cal_flags.append("holiday")
                if cal.is_festival:
                    cal_flags.append("festival")
                if cal.note:
                    cal_flags.append(cal.note)
            anomalies.append({
                "date": d["period"],
                "direction": "spike" if z > 0 else "drop",
                "z_score": round(float(z), 2),
                "revenue": d["revenue"],
                "baseline_mean_revenue": round(mean_rev, 2),
                "units": d["units"],
                "had_promotion": d["period"] in promo_dates,
                "calendar_context": ", ".join(cal_flags) if cal_flags else None,
            })

    anomalies.sort(key=lambda x: abs(x["z_score"]), reverse=True)
    return anomalies[:15]


def get_forecast_accuracy(db: Session, user_id: int, days: int = 30) -> dict[str, Any]:
    """Summarize historical predicted-vs-actual DailyEvaluation accuracy."""
    rows = (
        db.query(DailyEvaluation)
        .filter(
            DailyEvaluation.user_id == user_id,
            DailyEvaluation.skipped == False,
            DailyEvaluation.actual_units.isnot(None),
            DailyEvaluation.predicted_units.isnot(None),
        )
        .order_by(DailyEvaluation.date.desc())
        .limit(max(1, min(days, 90)))
        .all()
    )
    if not rows:
        return {"evaluated_days": 0, "mape_pct": None, "mae_units": None, "bias_units": None, "recent_days": []}

    abs_errs = [abs(r.actual_units - r.predicted_units) for r in rows]
    pct_errs = [abs(r.actual_units - r.predicted_units) / max(r.actual_units, 1.0) for r in rows]
    signed_errs = [r.predicted_units - r.actual_units for r in rows]

    return {
        "evaluated_days": len(rows),
        "mape_pct": round(float(np.mean(pct_errs)) * 100, 2),
        "mae_units": round(float(np.mean(abs_errs)), 2),
        "bias_units": round(float(np.mean(signed_errs)), 2),
        "recent_days": [
            {
                "date": r.date,
                "predicted_units": round(float(r.predicted_units), 1),
                "actual_units": round(float(r.actual_units), 1),
                "error_pct": round(float(r.error or 0.0) * 100, 1),
            }
            for r in rows[:10]
        ],
    }
