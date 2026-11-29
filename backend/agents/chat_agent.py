from datetime import datetime, timedelta
import json
from typing import Optional

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from sqlalchemy import func
from sqlalchemy.orm import Session

from core.database_models import (
    ABTest,
    BusinessCalendar,
    Notification,
    Order,
    OrderLineItem,
    Product,
)
from core.logger import get_logger
from ml.strategist import _has_configured_llm_key

logger = get_logger(__name__)


def create_chat_agent(
    predictions: dict,
    feature_importance: dict,
    model_metrics: dict,
    column_mapping: dict,
    price_demand_curve: list,
    user_id: Optional[int] = None,
    db: Optional[Session] = None,
):
    product_results = predictions.get("product_results") or []
    inventory_recs = predictions.get("inventory_recommendations") or []

    compact_products = [
        {
            "product": p.get("product"),
            "optimal_price": p.get("optimal_price"),
            "inventory_adjusted_price": p.get("inventory_adjusted_price"),
            "predicted_demand": p.get("predicted_demand"),
            "expected_revenue": p.get("expected_revenue"),
            "stock_status": p.get("stock_status"),
        }
        for p in product_results[:20]
    ]

    context = f"""
You are a pricing, sales analytics, and inventory intelligence assistant for a business owner.
You have tools to query live orders, revenue/profit trends, product catalog & margins, stock levels, business calendar events, A/B price tests, and demand model scenarios.
Use the data-querying tools whenever the user asks about their actual sales, orders, products, trends, inventory, calendar, or A/B tests.

PORTFOLIO MODEL SUMMARY:
- Optimization objective: {predictions.get('optimization_objective', 'revenue')}
- Winning model: {predictions.get('model_name') or 'AutoML ensemble'}
- Strategy: {predictions.get('strategy_explanation') or 'Chronological cross-validated demand forecasting'}
- Headline optimal/avg price: ${predictions.get('optimal_price')}
- Predicted daily demand: {predictions.get('predicted_demand')} units
- Expected daily revenue: ${predictions.get('expected_revenue')}

MODEL PERFORMANCE:
- R2 Score: {model_metrics.get('r2')}
- RMSE: {model_metrics.get('rmse')}
- MAE: {model_metrics.get('mae')}

PER-PRODUCT RECOMMENDATIONS:
{json.dumps(compact_products, indent=2)}

INVENTORY STATUS:
{json.dumps(inventory_recs[:20], indent=2)}

WHAT DRIVES DEMAND (feature importance):
{json.dumps(feature_importance, indent=2)}

Be conversational, concise, and practical. Cite exact numbers from the tools.
"""

    @tool
    def run_scenario(price: float, product_id: str = "") -> str:
        """Run a price scenario analysis. Optionally specify product_id for SKU-level simulation."""
        logger.info(f"Running scenario for price={price}, product_id={product_id}")
        curve = price_demand_curve
        target_opt = predictions.get("optimal_price")
        target_rev = predictions.get("expected_revenue")

        if product_id:
            match = next((p for p in product_results if p.get("product") == product_id), None)
            if match and match.get("curve"):
                curve = match["curve"]
                target_opt = match.get("optimal_price")
                target_rev = match.get("expected_revenue")

        if not curve:
            return "Price curve data is unavailable."

        closest = min(curve, key=lambda x: abs(x["price"] - price))
        outside = price < curve[0]["price"] or price > curve[-1]["price"]
        return json.dumps({
            "product_id": product_id or "portfolio",
            "requested_price": price,
            "closest_modeled_price": closest["price"],
            "predicted_demand": closest["predicted_demand"],
            "expected_revenue": closest["revenue"],
            "outside_observed_range": outside,
            "vs_optimal": {
                "price_diff": round(price - (target_opt or 0), 2),
                "revenue_diff": round(closest["revenue"] - (target_rev or 0), 2),
            },
        })

    @tool
    def get_feature_importance() -> str:
        """Return which factors most influence demand for this business."""
        if not feature_importance:
            return "Feature importance data is not available for this model."
        sorted_features = sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)
        lines = [f"- {feat}: {round(imp * 100, 1)}% influence" for feat, imp in sorted_features[:10]]
        return "Top demand drivers:\n" + "\n".join(lines)

    @tool
    def get_inventory_alerts() -> str:
        """Return products at risk of stockout, needing reorder, or overstocked, including live stock on hand."""
        live_stock = {}
        unread_alerts = 0
        if db is not None and user_id is not None:
            for p in db.query(Product).filter(Product.user_id == user_id).all():
                live_stock[p.product_id] = p.stock_on_hand
            unread_alerts = (
                db.query(Notification)
                .filter(
                    Notification.user_id == user_id,
                    Notification.is_read == False,
                    Notification.type.in_(["stockout_risk", "reorder_now"]),
                )
                .count()
            )
        if not inventory_recs:
            return json.dumps({"live_stock": live_stock, "unread_inventory_alerts": unread_alerts})
        enriched = []
        for rec in inventory_recs[:25]:
            item = dict(rec)
            if rec.get("product_id") in live_stock:
                item["live_stock_on_hand"] = live_stock[rec["product_id"]]
            enriched.append(item)
        return json.dumps({"unread_inventory_alerts": unread_alerts, "items": enriched})

    @tool
    def query_sales_summary(
        start_date: str = "",
        end_date: str = "",
        product_id: str = "",
        channel: str = "",
    ) -> str:
        """Query actual historical orders, revenue, profit, units sold, and channel breakdown. Dates use YYYY-MM-DD."""
        if db is None or user_id is None:
            return "Database access is not available."

        q = (
            db.query(OrderLineItem, Order)
            .join(Order, Order.order_id == OrderLineItem.order_id)
            .filter(OrderLineItem.user_id == user_id)
        )
        if start_date:
            q = q.filter(Order.date >= start_date)
        if end_date:
            q = q.filter(Order.date <= end_date)
        if product_id:
            q = q.filter(OrderLineItem.product_id == product_id)
        if channel:
            q = q.filter(func.lower(Order.channel) == channel.lower())

        rows = q.all()
        if not rows:
            return json.dumps({"orders": 0, "units_sold": 0, "revenue": 0.0, "profit": 0.0})

        order_ids = set()
        promo_orders = set()
        total_units = 0
        total_rev = 0.0
        total_cost = 0.0
        by_channel = {}

        prod_costs = {
            p.product_id: (p.cost or 0.0)
            for p in db.query(Product).filter(Product.user_id == user_id).all()
        }

        for item, order in rows:
            order_ids.add(order.order_id)
            if order.is_promotion:
                promo_orders.add(order.order_id)
            qty = int(item.quantity or 0)
            rev = float(item.unit_price) * qty
            unit_cost = float(item.unit_cost) if item.unit_cost is not None else float(prod_costs.get(item.product_id, 0.0))
            cost = unit_cost * qty
            total_units += qty
            total_rev += rev
            total_cost += cost
            ch = order.channel or "unspecified"
            if ch not in by_channel:
                by_channel[ch] = {"units": 0, "revenue": 0.0}
            by_channel[ch]["units"] += qty
            by_channel[ch]["revenue"] = round(by_channel[ch]["revenue"] + rev, 2)

        total_orders = len(order_ids)
        return json.dumps({
            "filters": {"start_date": start_date, "end_date": end_date, "product_id": product_id, "channel": channel},
            "total_orders": total_orders,
            "units_sold": total_units,
            "total_revenue": round(total_rev, 2),
            "total_profit": round(total_rev - total_cost, 2),
            "avg_order_value": round(total_rev / total_orders, 2) if total_orders else 0.0,
            "avg_unit_price": round(total_rev / total_units, 2) if total_units else 0.0,
            "promo_order_share_pct": round((len(promo_orders) / total_orders) * 100, 1) if total_orders else 0.0,
            "by_channel": by_channel,
        })

    @tool
    def get_top_products(
        metric: str = "revenue",
        limit: int = 5,
        ascending: bool = False,
        start_date: str = "",
        end_date: str = "",
    ) -> str:
        """Rank products by 'revenue', 'profit', 'units', or 'margin_pct'. Set ascending=True for bottom performers."""
        if db is None or user_id is None:
            return "Database access is not available."

        products = {
            p.product_id: p
            for p in db.query(Product).filter(Product.user_id == user_id).all()
        }
        q = (
            db.query(OrderLineItem, Order.date)
            .join(Order, Order.order_id == OrderLineItem.order_id)
            .filter(OrderLineItem.user_id == user_id)
        )
        if start_date:
            q = q.filter(Order.date >= start_date)
        if end_date:
            q = q.filter(Order.date <= end_date)

        agg = {}
        for item, _ in q.all():
            pid = item.product_id
            if pid not in agg:
                p = products.get(pid)
                agg[pid] = {
                    "product_id": pid,
                    "product_name": p.product_name if p else pid,
                    "units": 0,
                    "revenue": 0.0,
                    "cost": 0.0,
                }
            qty = int(item.quantity or 0)
            rev = float(item.unit_price) * qty
            p_cost = products[pid].cost if pid in products and products[pid].cost is not None else 0.0
            ucost = float(item.unit_cost) if item.unit_cost is not None else float(p_cost)
            agg[pid]["units"] += qty
            agg[pid]["revenue"] += rev
            agg[pid]["cost"] += ucost * qty

        ranked = []
        for entry in agg.values():
            rev = entry["revenue"]
            prof = rev - entry["cost"]
            ranked.append({
                "product_id": entry["product_id"],
                "product_name": entry["product_name"],
                "units": entry["units"],
                "revenue": round(rev, 2),
                "profit": round(prof, 2),
                "margin_pct": round((prof / rev) * 100, 1) if rev > 0 else 0.0,
            })

        sort_key = metric if metric in ("revenue", "profit", "units", "margin_pct") else "revenue"
        ranked.sort(key=lambda x: x[sort_key], reverse=not ascending)
        return json.dumps(ranked[: max(1, min(limit, 25))])

    @tool
    def get_sales_trend(period: str = "daily", days: int = 30, product_id: str = "") -> str:
        """Return recent 'daily' or 'weekly' sales trend (units, revenue, avg price) for the last N days."""
        if db is None or user_id is None:
            return "Database access is not available."

        q = (
            db.query(OrderLineItem, Order.date)
            .join(Order, Order.order_id == OrderLineItem.order_id)
            .filter(OrderLineItem.user_id == user_id)
        )
        if product_id:
            q = q.filter(OrderLineItem.product_id == product_id)

        rows = q.all()
        if not rows:
            return "No sales history found."

        max_date_str = max(d for _, d in rows)
        max_dt = datetime.strptime(max_date_str, "%Y-%m-%d")
        cutoff_str = (max_dt - timedelta(days=max(1, days))).strftime("%Y-%m-%d")

        buckets = {}
        for item, date_str in rows:
            if date_str < cutoff_str:
                continue
            key = date_str
            if period == "weekly":
                dt = datetime.strptime(date_str, "%Y-%m-%d")
                key = f"{dt.isocalendar().year}-W{dt.isocalendar().week:02d}"
            if key not in buckets:
                buckets[key] = {"period": key, "units": 0, "revenue": 0.0}
            qty = int(item.quantity or 0)
            buckets[key]["units"] += qty
            buckets[key]["revenue"] += float(item.unit_price) * qty

        trend = []
        for k in sorted(buckets.keys()):
            b = buckets[k]
            trend.append({
                "period": k,
                "units": b["units"],
                "revenue": round(b["revenue"], 2),
                "avg_price": round(b["revenue"] / b["units"], 2) if b["units"] else 0.0,
            })
        return json.dumps(trend[-30:])

    @tool
    def get_product_details(product_id: str = "") -> str:
        """Get product catalog details (base_price, cost, min/max guardrails, stock_on_hand, lead_time_days, margin)."""
        if db is None or user_id is None:
            return "Database access is not available."

        q = db.query(Product).filter(Product.user_id == user_id)
        if product_id:
            q = q.filter(Product.product_id == product_id)
        items = []
        for p in q.order_by(Product.product_id.asc()).limit(30).all():
            margin = None
            if p.base_price and p.cost is not None and p.base_price > 0:
                margin = round(((p.base_price - p.cost) / p.base_price) * 100, 1)
            items.append({
                "product_id": p.product_id,
                "product_name": p.product_name,
                "category": p.category,
                "base_price": p.base_price,
                "cost": p.cost,
                "margin_pct": margin,
                "min_price": p.min_price,
                "max_price": p.max_price,
                "stock_on_hand": p.stock_on_hand,
                "lead_time_days": p.lead_time_days,
                "service_level": p.service_level,
            })
        return json.dumps(items)

    @tool
    def get_business_calendar_events(start_date: str = "", end_date: str = "") -> str:
        """Return marked business calendar events (closed days, holidays, festivals, notes)."""
        if db is None or user_id is None:
            return "Database access is not available."

        q = db.query(BusinessCalendar).filter(BusinessCalendar.user_id == user_id)
        if start_date:
            q = q.filter(BusinessCalendar.date >= start_date)
        if end_date:
            q = q.filter(BusinessCalendar.date <= end_date)
        events = [
            {
                "date": e.date,
                "is_closed": e.is_closed,
                "is_holiday": e.is_holiday,
                "is_festival": e.is_festival,
                "note": e.note,
            }
            for e in q.order_by(BusinessCalendar.date.asc()).limit(50).all()
        ]
        return json.dumps(events)

    @tool
    def get_ab_tests_summary() -> str:
        """Return active and completed A/B price tests with Variant A vs Variant B performance and statistical significance."""
        if db is None or user_id is None:
            return "Database access is not available."

        from api.ab_tests import compute_ab_test_metrics

        tests = (
            db.query(ABTest)
            .filter(ABTest.user_id == user_id)
            .order_by(ABTest.created_at.desc())
            .limit(15)
            .all()
        )
        summaries = []
        for t in tests:
            m = compute_ab_test_metrics(t, user_id, db)
            summaries.append({
                "id": m["id"],
                "name": m["name"],
                "product_id": m["product_id"],
                "status": m["status"],
                "active_variant": m["active_variant"],
                "variant_a": m["variant_a"],
                "variant_b": m["variant_b"],
                "lift_pct": m["lift_pct"],
                "p_value": m["p_value"],
                "is_significant": m["is_significant"],
                "winner": m["winner"] or m["recommended_winner"],
            })
        return json.dumps(summaries)

    tools = [
        run_scenario,
        get_feature_importance,
        get_inventory_alerts,
        query_sales_summary,
        get_top_products,
        get_sales_trend,
        get_product_details,
        get_business_calendar_events,
        get_ab_tests_summary,
    ]

    def _fallback_answer(message: str) -> str:
        q = message.lower()
        if any(k in q for k in ("sales", "revenue", "orders", "how much", "profit", "total")):
            summary = json.loads(query_sales_summary.invoke({}))
            top = json.loads(get_top_products.invoke({"metric": "revenue", "limit": 3}))
            top_str = ", ".join(f"{t['product_id']} (${t['revenue']})" for t in top) if top else "N/A"
            return (
                f"Sales summary across {summary.get('total_orders', 0)} orders: "
                f"{summary.get('units_sold', 0)} units sold, "
                f"${summary.get('total_revenue', 0)} total revenue, "
                f"${summary.get('total_profit', 0)} estimated profit "
                f"(avg order value ${summary.get('avg_order_value', 0)}). "
                f"Top products by revenue: {top_str}."
            )
        if any(k in q for k in ("a/b", "ab test", "experiment", "variant")):
            return f"A/B price tests summary: {get_ab_tests_summary.invoke({})}"
        if any(k in q for k in ("stock", "inventory", "reorder", "alert")):
            return f"Live inventory status: {get_inventory_alerts.invoke({})}"
        if any(k in q for k in ("trend", "recent", "week", "day")):
            return f"Recent sales trend: {get_sales_trend.invoke({'period': 'daily', 'days': 14})}"

        top_driver = next(iter(feature_importance), "price") if feature_importance else "price"
        at_risk = [r["product_id"] for r in inventory_recs if r.get("stock_status") in ("stockout_risk", "reorder_now")]
        risk_note = f" Products needing attention/reorder: {', '.join(at_risk)}." if at_risk else ""
        return (
            f"LLM chat key is not configured, so here is a direct model summary: "
            f"Using {predictions.get('model_name') or 'AutoML'}, headline expected daily revenue is "
            f"${predictions.get('expected_revenue')} across {predictions.get('predicted_demand')} predicted units, "
            f"with '{top_driver}' as the top demand driver.{risk_note}"
        )

    def chat(message: str, history: list) -> str:
        if not _has_configured_llm_key():
            return _fallback_answer(message)

        from core.llm import get_llm

        llm = get_llm()
        llm_with_tools = llm.bind_tools(tools)

        messages = [SystemMessage(content=context)]
        for msg in history:
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            else:
                messages.append(AIMessage(content=msg["content"]))
        messages.append(HumanMessage(content=message))

        tool_map = {t.name: t for t in tools}
        response = llm_with_tools.invoke(messages)

        for _ in range(4):
            tool_calls = getattr(response, "tool_calls", None)
            if not tool_calls:
                break
            messages.append(response)
            for tool_call in tool_calls:
                tool_name = tool_call["name"]
                tool_args = tool_call.get("args", {})
                target_tool = tool_map.get(tool_name)
                tool_result = target_tool.invoke(tool_args) if target_tool else f"Unknown tool: {tool_name}"
                messages.append(
                    ToolMessage(content=str(tool_result), tool_call_id=tool_call["id"])
                )
            response = llm_with_tools.invoke(messages)

        return response.content

    return chat
