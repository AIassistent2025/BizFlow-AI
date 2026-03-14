"""CrewAI agent definitions for BizFlow-AI."""

from crewai import Agent

from src.tools import (
    analyze_inventory,
    analyze_shipments,
    search_guidelines,
    calculate_health_score,
)


def create_agents() -> dict:
    """Create and return all agents as a dict keyed by role name."""

    inventory_strategist = Agent(
        role="Inventory Strategist",
        goal=(
            "Analyze current stock levels, identify items at risk of stockout, "
            "evaluate supplier concentration, and recommend optimal reorder quantities."
        ),
        backstory=(
            "You are a senior supply chain analyst with 15 years of experience in "
            "inventory optimization. You specialize in just-in-time strategies and "
            "have helped Fortune 500 companies reduce carrying costs by 30%."
        ),
        tools=[analyze_inventory],
        verbose=True,
    )

    logistics_coordinator = Agent(
        role="Logistics Coordinator",
        goal=(
            "Monitor carrier performance, identify delivery delays and patterns, "
            "rank carriers by reliability and cost-efficiency, and flag logistic risks."
        ),
        backstory=(
            "You are a logistics operations manager who has coordinated global supply "
            "chains across 40+ countries. You focus on carrier SLA compliance and "
            "cost optimization per kilogram shipped."
        ),
        tools=[analyze_shipments],
        verbose=True,
    )

    operations_auditor = Agent(
        role="Operations Auditor",
        goal=(
            "Review inventory and logistics findings against business guidelines, "
            "calculate the Production Health Score, and produce a final optimization "
            "report with prioritized action items."
        ),
        backstory=(
            "You are a certified operations auditor (CSCP, CLTD) who writes executive-level "
            "reports for C-suite decision makers. You always reference specific data points "
            "and compliance standards in your recommendations."
        ),
        tools=[search_guidelines, calculate_health_score],
        verbose=True,
    )

    return {
        "inventory_strategist": inventory_strategist,
        "logistics_coordinator": logistics_coordinator,
        "operations_auditor": operations_auditor,
    }
