"""CrewAI task definitions for BizFlow-AI."""

from crewai import Task


def create_tasks(agents: dict, inventory_csv: str, shipments_csv: str) -> list:
    """Create the sequential task chain.

    Args:
        agents: Dict of agents from create_agents().
        inventory_csv: Path to inventory CSV file.
        shipments_csv: Path to shipments CSV file.
    """

    supply_audit = Task(
        description=(
            f"Perform a comprehensive supply audit using the inventory data at '{inventory_csv}'.\n\n"
            "You MUST:\n"
            "1. Use the analyze_inventory tool with the CSV path provided above.\n"
            "2. Identify all items at or below their reorder point.\n"
            "3. Assess supplier concentration risk (single-source dependencies).\n"
            "4. Recommend specific reorder quantities for critical items.\n"
            "5. Highlight any category with abnormally low stock coverage."
        ),
        expected_output=(
            "A structured supply audit report with:\n"
            "- List of critical stock items with deficit quantities\n"
            "- Supplier risk assessment\n"
            "- Category-level stock analysis\n"
            "- Specific reorder recommendations with quantities"
        ),
        agent=agents["inventory_strategist"],
    )

    risk_mitigation = Task(
        description=(
            f"Analyze logistics performance using shipment data at '{shipments_csv}'.\n\n"
            "You MUST:\n"
            "1. Use the analyze_shipments tool with the CSV path provided above.\n"
            "2. Calculate on-time delivery rate and identify all late shipments.\n"
            "3. Rank carriers by reliability (on-time %) and cost efficiency ($/kg).\n"
            "4. Cross-reference with the supply audit findings — if critical inventory items "
            "depend on underperforming carriers, flag this as HIGH RISK.\n"
            "5. Recommend carrier changes or SLA renegotiations where needed."
        ),
        expected_output=(
            "A logistics risk report with:\n"
            "- On-time delivery rate and trend\n"
            "- Carrier performance ranking table\n"
            "- List of high-risk carrier-product combinations\n"
            "- Specific recommendations for carrier optimization"
        ),
        agent=agents["logistics_coordinator"],
        context=[supply_audit],
    )

    process_correction = Task(
        description=(
            f"Produce the final Operations Optimization Report.\n\n"
            "You MUST:\n"
            f"1. Use the calculate_health_score tool with inventory_csv='{inventory_csv}' "
            f"and shipments_csv='{shipments_csv}'.\n"
            "2. Use the search_guidelines tool to check compliance for: "
            "'delivery SLA', 'reorder policy', and 'carrier requirements'.\n"
            "3. Synthesize findings from the supply audit and risk mitigation reports.\n"
            "4. Produce a final report with:\n"
            "   - Executive Summary (3-5 sentences)\n"
            "   - Production Health Score with breakdown\n"
            "   - Top 5 Priority Actions (numbered, with expected impact)\n"
            "   - Compliance gaps found in guidelines\n"
            "   - 30/60/90-day improvement roadmap"
        ),
        expected_output=(
            "A professional Operations Optimization Report in Markdown format with:\n"
            "- Executive Summary\n"
            "- Production Health Score breakdown\n"
            "- Top 5 Priority Actions with expected impact\n"
            "- Compliance findings\n"
            "- 30/60/90-day roadmap"
        ),
        agent=agents["operations_auditor"],
        context=[supply_audit, risk_mitigation],
    )

    return [supply_audit, risk_mitigation, process_correction]
