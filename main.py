"""BizFlow-AI — CLI entry point for running the operations audit."""

import argparse
import os
import sys

from dotenv import load_dotenv
from crewai import Crew, Process

from src.agents import create_agents
from src.tasks import create_tasks


def main():
    load_dotenv()

    if not os.getenv("OPENAI_API_KEY"):
        print("Error: OPENAI_API_KEY not set. Copy .env.example to .env and add your key.")
        sys.exit(1)

    parser = argparse.ArgumentParser(
        description="BizFlow-AI: Autonomous Logistics & Operations Orchestrator"
    )
    parser.add_argument(
        "--inventory",
        default="data/sample_inventory.csv",
        help="Path to inventory CSV (default: data/sample_inventory.csv)",
    )
    parser.add_argument(
        "--shipments",
        default="data/sample_shipments.csv",
        help="Path to shipments CSV (default: data/sample_shipments.csv)",
    )
    parser.add_argument(
        "--model",
        default="gpt-4o-mini",
        help="LLM model name (default: gpt-4o-mini)",
    )
    args = parser.parse_args()

    for path in [args.inventory, args.shipments]:
        if not os.path.exists(path):
            print(f"Error: File not found — {path}")
            sys.exit(1)

    print("=" * 60)
    print("  BizFlow-AI: Operations Audit")
    print("=" * 60)
    print(f"  Inventory: {args.inventory}")
    print(f"  Shipments: {args.shipments}")
    print(f"  Model:     {args.model}")
    print("=" * 60)

    os.environ["OPENAI_MODEL_NAME"] = args.model

    agents = create_agents()
    tasks = create_tasks(agents, args.inventory, args.shipments)

    crew = Crew(
        agents=list(agents.values()),
        tasks=tasks,
        process=Process.sequential,
        verbose=True,
    )

    result = crew.kickoff()

    print("\n" + "=" * 60)
    print("  OPERATIONS OPTIMIZATION REPORT")
    print("=" * 60)
    print(result.raw)


if __name__ == "__main__":
    main()
