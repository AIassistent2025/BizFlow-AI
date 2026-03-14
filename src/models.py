"""Pydantic models for inventory and shipment data."""

from pydantic import BaseModel


class InventoryItem(BaseModel):
    sku: str
    product_name: str
    category: str
    quantity: int
    reorder_point: int
    unit_cost: float
    supplier: str
    warehouse: str


class Shipment(BaseModel):
    shipment_id: str
    origin: str
    destination: str
    carrier: str
    ship_date: str
    expected_delivery: str
    actual_delivery: str | None
    status: str
    weight_kg: float
    cost_usd: float


class HealthScore(BaseModel):
    overall: float
    inventory_score: float
    logistics_score: float
    stockout_risk_count: int
    late_delivery_rate: float
