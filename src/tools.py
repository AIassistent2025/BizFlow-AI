"""Custom CrewAI tools for BizFlow-AI."""

import os
from pathlib import Path

import pandas as pd
from crewai.tools import tool


@tool
def analyze_inventory(csv_path: str) -> str:
    """Analyze inventory CSV — stock levels, shortages, coverage, and cost breakdown.

    Args:
        csv_path: Path to the inventory CSV file.
    """
    if not os.path.exists(csv_path):
        return f"Error: File not found — {csv_path}"

    df = pd.read_csv(csv_path)

    total_items = len(df)
    total_value = (df["quantity"] * df["unit_cost"]).sum()

    # Items below reorder point (critical)
    critical = df[df["quantity"] <= df["reorder_point"]]
    critical_items = []
    for _, row in critical.iterrows():
        deficit = row["reorder_point"] - row["quantity"]
        critical_items.append(
            f"  - {row['sku']} ({row['product_name']}): "
            f"{row['quantity']} in stock, reorder point {row['reorder_point']}, "
            f"deficit {deficit}, supplier: {row['supplier']}"
        )

    # Category breakdown
    cat_summary = df.groupby("category").agg(
        items=("sku", "count"),
        total_qty=("quantity", "sum"),
        avg_cost=("unit_cost", "mean"),
    ).to_string()

    # Supplier concentration
    supplier_counts = df["supplier"].value_counts()
    top_supplier = supplier_counts.index[0]
    top_supplier_pct = round(supplier_counts.iloc[0] / total_items * 100, 1)

    # Warehouse distribution
    wh_summary = df.groupby("warehouse")["quantity"].sum().to_string()

    lines = [
        "=== INVENTORY ANALYSIS ===",
        f"Total SKUs: {total_items}",
        f"Total inventory value: ${total_value:,.2f}",
        "",
        f"CRITICAL — {len(critical)} items at or below reorder point:",
        "\n".join(critical_items) if critical_items else "  None — all stock levels healthy",
        "",
        "CATEGORY BREAKDOWN:",
        cat_summary,
        "",
        f"SUPPLIER CONCENTRATION: {top_supplier} supplies {top_supplier_pct}% of SKUs",
        "",
        "WAREHOUSE STOCK:",
        wh_summary,
    ]
    return "\n".join(lines)


@tool
def analyze_shipments(csv_path: str) -> str:
    """Analyze shipments CSV — delivery performance, carrier ranking, delays.

    Args:
        csv_path: Path to the shipments CSV file.
    """
    if not os.path.exists(csv_path):
        return f"Error: File not found — {csv_path}"

    df = pd.read_csv(csv_path)

    total = len(df)
    delivered = df[df["status"] == "Delivered"].copy()
    in_transit = df[df["status"] == "In Transit"]
    failed = df[~df["status"].isin(["Delivered", "In Transit"])]

    # On-time delivery rate
    if not delivered.empty:
        delivered["actual_dt"] = pd.to_datetime(delivered["actual_delivery"])
        delivered["expected_dt"] = pd.to_datetime(delivered["expected_delivery"])
        delivered["delay_days"] = (delivered["actual_dt"] - delivered["expected_dt"]).dt.days
        on_time = delivered[delivered["delay_days"] <= 0]
        on_time_rate = round(len(on_time) / len(delivered) * 100, 1)
        avg_delay = round(delivered["delay_days"].mean(), 1)
        max_delay = delivered["delay_days"].max()

        # Late shipments
        late = delivered[delivered["delay_days"] > 0]
        late_details = []
        for _, row in late.iterrows():
            late_details.append(
                f"  - {row['shipment_id']}: {row['carrier']}, "
                f"{row['origin']}→{row['destination']}, "
                f"{row['delay_days']} days late"
            )
    else:
        on_time_rate = 0
        avg_delay = 0
        max_delay = 0
        late_details = []

    # Carrier performance
    if not delivered.empty:
        carrier_perf = delivered.groupby("carrier").agg(
            shipments=("shipment_id", "count"),
            avg_delay=("delay_days", "mean"),
            avg_cost=("cost_usd", "mean"),
        ).round(1).to_string()
    else:
        carrier_perf = "  No delivered shipments to analyze"

    # Cost analysis
    total_cost = df["cost_usd"].sum()
    avg_cost_kg = round(total_cost / df["weight_kg"].sum(), 2) if df["weight_kg"].sum() > 0 else 0

    lines = [
        "=== SHIPMENTS ANALYSIS ===",
        f"Total shipments: {total}",
        f"  Delivered: {len(delivered)}",
        f"  In Transit: {len(in_transit)}",
        f"  Failed/Returned: {len(failed)}",
        "",
        f"ON-TIME DELIVERY RATE: {on_time_rate}%",
        f"Average delay: {avg_delay} days",
        f"Maximum delay: {max_delay} days",
        "",
        f"LATE DELIVERIES ({len(late_details)}):",
        "\n".join(late_details) if late_details else "  None — all deliveries on time",
        "",
        "CARRIER PERFORMANCE:",
        carrier_perf,
        "",
        f"TOTAL LOGISTICS COST: ${total_cost:,.2f}",
        f"Average cost per kg: ${avg_cost_kg}",
    ]
    return "\n".join(lines)


@tool
def search_guidelines(query: str) -> str:
    """Search business guidelines and compliance documents for relevant policies.

    Args:
        query: Search query (e.g. 'delivery SLA', 'reorder policy', 'carrier requirements').
    """
    data_dir = Path("data")
    if not data_dir.exists():
        return "Error: data/ directory not found"

    results = []
    query_lower = query.lower()
    keywords = query_lower.split()

    for file_path in data_dir.glob("*.txt"):
        text = file_path.read_text(encoding="utf-8")
        paragraphs = text.split("\n\n")

        for para in paragraphs:
            para_lower = para.lower()
            if any(kw in para_lower for kw in keywords):
                results.append(f"[{file_path.name}]\n{para.strip()}")

    if not results:
        return f"No guidelines found matching '{query}'"

    return f"Found {len(results)} relevant sections:\n\n" + "\n\n---\n\n".join(results[:5])


@tool
def calculate_health_score(inventory_csv: str, shipments_csv: str) -> str:
    """Calculate Production Health Score (0-100) from inventory and shipment data.

    Formula:
    - Inventory Score (40%): % of items above reorder point
    - Logistics Score (40%): on-time delivery rate
    - Cost Efficiency (20%): based on cost-per-kg vs benchmark

    Args:
        inventory_csv: Path to inventory CSV.
        shipments_csv: Path to shipments CSV.
    """
    if not os.path.exists(inventory_csv) or not os.path.exists(shipments_csv):
        return "Error: CSV files not found"

    inv_df = pd.read_csv(inventory_csv)
    ship_df = pd.read_csv(shipments_csv)

    # Inventory score: % items above reorder point
    healthy = inv_df[inv_df["quantity"] > inv_df["reorder_point"]]
    inv_score = round(len(healthy) / len(inv_df) * 100, 1)

    # Logistics score: on-time delivery rate
    delivered = ship_df[ship_df["status"] == "Delivered"].copy()
    if not delivered.empty:
        delivered["actual_dt"] = pd.to_datetime(delivered["actual_delivery"])
        delivered["expected_dt"] = pd.to_datetime(delivered["expected_delivery"])
        delivered["delay_days"] = (delivered["actual_dt"] - delivered["expected_dt"]).dt.days
        on_time = delivered[delivered["delay_days"] <= 0]
        log_score = round(len(on_time) / len(delivered) * 100, 1)
    else:
        log_score = 0.0

    # Cost efficiency: benchmark $0.50/kg = 100, $2.00/kg = 0
    total_cost = ship_df["cost_usd"].sum()
    total_weight = ship_df["weight_kg"].sum()
    cost_per_kg = total_cost / total_weight if total_weight > 0 else 2.0
    cost_score = max(0, min(100, round((2.0 - cost_per_kg) / 1.5 * 100, 1)))

    # Weighted overall
    overall = round(inv_score * 0.4 + log_score * 0.4 + cost_score * 0.2, 1)

    stockout_risk = len(inv_df[inv_df["quantity"] <= inv_df["reorder_point"]])
    late_rate = round(100 - log_score, 1)

    lines = [
        "=== PRODUCTION HEALTH SCORE ===",
        "",
        f"  OVERALL SCORE: {overall}/100",
        "",
        f"  Inventory Health:   {inv_score}/100  (weight: 40%)",
        f"  Logistics Health:   {log_score}/100  (weight: 40%)",
        f"  Cost Efficiency:    {cost_score}/100  (weight: 20%)",
        "",
        f"  Stockout Risk Items: {stockout_risk}",
        f"  Late Delivery Rate:  {late_rate}%",
        f"  Cost per kg:         ${cost_per_kg:.2f}",
        "",
        "RATING: " + _rate(overall),
    ]
    return "\n".join(lines)


def _rate(score: float) -> str:
    if score >= 90:
        return "EXCELLENT — Operations running optimally"
    if score >= 75:
        return "GOOD — Minor improvements needed"
    if score >= 60:
        return "FAIR — Several issues require attention"
    if score >= 40:
        return "POOR — Significant operational risks detected"
    return "CRITICAL — Immediate intervention required"
