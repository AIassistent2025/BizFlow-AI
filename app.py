"""BizFlow-AI — Streamlit dashboard for operations auditing."""

import os
import tempfile

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="BizFlow-AI", page_icon="📦", layout="wide")
st.title("📦 BizFlow-AI: Operations Orchestrator")

# ── Sidebar ───────────────────────────────────────────────────────────────────

with st.sidebar:
    st.header("Configuration")

    api_key = st.text_input("OpenAI API Key", type="password", value=os.getenv("OPENAI_API_KEY", ""))
    model = st.selectbox("Model", ["gpt-4o-mini", "gpt-4o", "gpt-4-turbo"], index=0)

    st.divider()
    st.header("Data Sources")

    use_sample = st.checkbox("Use sample data", value=True)

    if use_sample:
        inv_path = "data/sample_inventory.csv"
        ship_path = "data/sample_shipments.csv"
    else:
        inv_file = st.file_uploader("Upload Inventory CSV", type=["csv"])
        ship_file = st.file_uploader("Upload Shipments CSV", type=["csv"])
        inv_path = None
        ship_path = None

        if inv_file:
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".csv")
            tmp.write(inv_file.read())
            inv_path = tmp.name
            tmp.close()

        if ship_file:
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".csv")
            tmp.write(ship_file.read())
            ship_path = tmp.name
            tmp.close()

# ── Health Score Display ──────────────────────────────────────────────────────


def compute_health_score(inv_df: pd.DataFrame, ship_df: pd.DataFrame) -> dict:
    """Compute Production Health Score from dataframes."""
    # Inventory score
    healthy = inv_df[inv_df["quantity"] > inv_df["reorder_point"]]
    inv_score = round(len(healthy) / len(inv_df) * 100, 1)

    # Logistics score
    delivered = ship_df[ship_df["status"] == "Delivered"].copy()
    if not delivered.empty:
        delivered["actual_dt"] = pd.to_datetime(delivered["actual_delivery"])
        delivered["expected_dt"] = pd.to_datetime(delivered["expected_delivery"])
        delivered["delay_days"] = (delivered["actual_dt"] - delivered["expected_dt"]).dt.days
        on_time = delivered[delivered["delay_days"] <= 0]
        log_score = round(len(on_time) / len(delivered) * 100, 1)
    else:
        log_score = 0.0

    # Cost efficiency
    total_cost = ship_df["cost_usd"].sum()
    total_weight = ship_df["weight_kg"].sum()
    cost_per_kg = total_cost / total_weight if total_weight > 0 else 2.0
    cost_score = max(0, min(100, round((2.0 - cost_per_kg) / 1.5 * 100, 1)))

    overall = round(inv_score * 0.4 + log_score * 0.4 + cost_score * 0.2, 1)

    return {
        "overall": overall,
        "inventory": inv_score,
        "logistics": log_score,
        "cost": cost_score,
        "cost_per_kg": round(cost_per_kg, 2),
        "stockout_risk": len(inv_df[inv_df["quantity"] <= inv_df["reorder_point"]]),
    }


# ── Main Content ──────────────────────────────────────────────────────────────

if inv_path and ship_path and os.path.exists(inv_path) and os.path.exists(ship_path):
    inv_df = pd.read_csv(inv_path)
    ship_df = pd.read_csv(ship_path)

    # Health Score
    score = compute_health_score(inv_df, ship_df)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        color = "normal" if score["overall"] >= 75 else ("off" if score["overall"] >= 50 else "inverse")
        st.metric("Overall Health", f"{score['overall']}/100")
    with col2:
        st.metric("Inventory Health", f"{score['inventory']}/100")
    with col3:
        st.metric("Logistics Health", f"{score['logistics']}/100")
    with col4:
        st.metric("Stockout Risks", score["stockout_risk"])

    st.divider()

    # Data preview tabs
    tab1, tab2, tab3 = st.tabs(["Inventory Data", "Shipments Data", "AI Audit Report"])

    with tab1:
        st.subheader("Inventory Overview")

        critical = inv_df[inv_df["quantity"] <= inv_df["reorder_point"]]
        if not critical.empty:
            st.warning(f"{len(critical)} items at or below reorder point!")
            st.dataframe(critical, use_container_width=True)

        st.subheader("All Inventory")
        st.dataframe(inv_df, use_container_width=True)

    with tab2:
        st.subheader("Shipments Overview")

        delivered = ship_df[ship_df["status"] == "Delivered"].copy()
        if not delivered.empty:
            delivered["actual_dt"] = pd.to_datetime(delivered["actual_delivery"])
            delivered["expected_dt"] = pd.to_datetime(delivered["expected_delivery"])
            delivered["delay_days"] = (delivered["actual_dt"] - delivered["expected_dt"]).dt.days
            late = delivered[delivered["delay_days"] > 0]
            if not late.empty:
                st.warning(f"{len(late)} late deliveries detected!")
                st.dataframe(late, use_container_width=True)

        st.subheader("All Shipments")
        st.dataframe(ship_df, use_container_width=True)

    with tab3:
        st.subheader("Run AI Operations Audit")
        st.info("This will run 3 AI agents sequentially: Inventory Strategist → Logistics Coordinator → Operations Auditor")

        if not api_key:
            st.error("Set your OpenAI API key in the sidebar to run the audit.")
        elif st.button("Run Full Audit", type="primary"):
            os.environ["OPENAI_API_KEY"] = api_key
            os.environ["OPENAI_MODEL_NAME"] = model

            with st.spinner("Running AI agents... this may take 1-2 minutes"):
                try:
                    from src.agents import create_agents
                    from src.tasks import create_tasks
                    from crewai import Crew, Process

                    agents = create_agents()
                    tasks = create_tasks(agents, inv_path, ship_path)

                    crew = Crew(
                        agents=list(agents.values()),
                        tasks=tasks,
                        process=Process.sequential,
                        verbose=False,
                    )

                    result = crew.kickoff()
                    st.markdown("### Operations Optimization Report")
                    st.markdown(result.raw)

                except Exception as e:
                    st.error(f"Audit failed: {e}")

else:
    st.info("Upload inventory and shipments CSVs in the sidebar, or enable 'Use sample data'.")
