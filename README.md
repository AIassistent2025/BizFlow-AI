# BizFlow-AI

**Autonomous Logistics & Operations Orchestrator** — a multi-agent system that analyzes real operational data (inventory + shipments) and produces actionable optimization reports.

Built with CrewAI, LangChain, pandas, and Streamlit.

---

## What It Does

Upload your **inventory CSV** and **shipments CSV** — three AI agents work sequentially to:

1. **Audit** stock levels, find shortages, assess supplier risks
2. **Analyze** carrier performance, flag late deliveries, rank logistics partners
3. **Produce** a final Operations Optimization Report with a Production Health Score and a 30/60/90-day roadmap

---

## Architecture

```mermaid
graph TD
    A[Inventory CSV] --> T1[Inventory\nStrategist]
    B[Shipments CSV] --> T2[Logistics\nCoordinator]
    C[Guidelines] --> T3[Operations\nAuditor]

    T1 -->|Supply Audit| T2
    T2 -->|Risk Report| T3
    T3 --> R[Optimization\nReport]

    subgraph CrewAI
        T1
        T2
        T3
    end

    R --> D[Streamlit]
    R --> E[CLI]

    style A fill:#42a5f5,color:#000
    style B fill:#42a5f5,color:#000
    style C fill:#66bb6a,color:#000
    style T1 fill:#ff9800,color:#000
    style T2 fill:#ff9800,color:#000
    style T3 fill:#ff9800,color:#000
    style R fill:#ab47bc,color:#fff
    style D fill:#78909c,color:#fff
    style E fill:#78909c,color:#fff
```

## Agent Flow

```mermaid
sequenceDiagram
    participant U as User
    participant IS as Inventory Strategist
    participant LC as Logistics Coordinator
    participant OA as Operations Auditor

    U->>IS: Inventory CSV
    IS->>IS: analyze_inventory tool
    IS->>LC: Supply Audit Report

    U->>LC: Shipments CSV
    LC->>LC: analyze_shipments tool
    LC->>OA: Risk Mitigation Report

    OA->>OA: calculate_health_score tool
    OA->>OA: search_guidelines tool
    OA->>U: Final Optimization Report
```

---

## Tools

| Tool | Description |
|---|---|
| `analyze_inventory` | Parse inventory CSV — stock levels, critical items, supplier concentration |
| `analyze_shipments` | Parse shipments CSV — delivery rates, carrier ranking, delays |
| `search_guidelines` | RAG search across business guideline documents |
| `calculate_health_score` | Compute Production Health Score (0-100) with weighted formula |

### Production Health Score Formula

| Component | Weight | Metric |
|---|---|---|
| Inventory Health | 40% | % of items above reorder point |
| Logistics Health | 40% | On-time delivery rate |
| Cost Efficiency | 20% | Blended cost/kg vs $1.20 benchmark |

---

## Setup

**1. Clone the repository**
```bash
git clone https://github.com/AIassistent2025/BizFlow-AI.git
cd BizFlow-AI
```

**2. Create a virtual environment**
```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Configure your API key**
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

---

## Usage

### CLI

**Run with sample data:**
```bash
python main.py
```

**Run with your own CSVs:**
```bash
python main.py --inventory path/to/inventory.csv --shipments path/to/shipments.csv
```

**Use a different model:**
```bash
python main.py --model gpt-4o
```

### Streamlit Dashboard

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501). The dashboard shows:
- **Production Health Score** with breakdown metrics
- **Inventory tab** — critical items, full stock table
- **Shipments tab** — late deliveries, all shipments
- **AI Audit tab** — run the full 3-agent audit and get the optimization report

---

## Sample Data

The `data/` directory includes realistic sample files:

| File | Description |
|---|---|
| `sample_inventory.csv` | 20 SKUs across 5 categories, 4 warehouses, multiple suppliers |
| `sample_shipments.csv` | 25 shipments via 4 carriers, mix of delivered/in-transit/late |
| `guidelines.txt` | Business operations guidelines (SLAs, reorder policies, compliance) |

The sample data is designed with built-in problems for the agents to find:
- 7 items at or below reorder point (SKU-001, 003, 006, 007, 011, 017, 018, 020)
- 5 late deliveries (FedEx and UPS underperforming)
- Supplier concentration risks

---

## CSV Format

**Inventory CSV** — required columns:
```
sku, product_name, category, quantity, reorder_point, unit_cost, supplier, warehouse
```

**Shipments CSV** — required columns:
```
shipment_id, origin, destination, carrier, ship_date, expected_delivery, actual_delivery, status, weight_kg, cost_usd
```

---

## Project Structure

```
BizFlow-AI/
├── src/
│   ├── __init__.py
│   ├── agents.py        # 3 CrewAI agents (Inventory, Logistics, Auditor)
│   ├── tasks.py         # Sequential task chain with context passing
│   ├── tools.py         # 4 custom tools (CSV analysis, RAG, health score)
│   └── models.py        # Pydantic data models
├── tests/
│   ├── __init__.py
│   └── test_core.py     # 22 unit tests
├── data/
│   ├── sample_inventory.csv
│   ├── sample_shipments.csv
│   └── guidelines.txt
├── app.py               # Streamlit dashboard
├── main.py              # CLI entry point
├── requirements.txt
├── .env.example
└── .gitignore
```

---

## Running Tests

```bash
pytest tests/ -v
```

All tests run offline — no API keys or external calls needed.

---

## Tech Stack

| Component | Technology |
|---|---|
| Multi-Agent Orchestration | CrewAI (sequential process) |
| LLM | OpenAI gpt-4o-mini (configurable) |
| Data Processing | pandas |
| Data Models | Pydantic v2 |
| Guideline Search | Keyword-based RAG over text documents |
| Web UI | Streamlit |
| CLI | argparse |
| Testing | pytest |

---

## License

MIT
