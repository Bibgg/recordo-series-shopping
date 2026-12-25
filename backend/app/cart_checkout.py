from __future__ import annotations

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Query
from pydantic import BaseModel

router = APIRouter(prefix="/api/v1/cart", tags=["cart-checkout"])


class CartItemInput(BaseModel):
    product_id: str
    name: str
    unit_label: str = "1 unit"
    unit_price_npr: float
    mrp_npr: float
    quantity: int = 1
    tag: Optional[str] = None


class SavedAddress(BaseModel):
    id: str
    label: str
    line: str
    distance_km: Optional[float] = None
    eta_minutes: int = 14


class BillSummary(BaseModel):
    item_total_npr: float
    mrp_total_npr: float
    delivery_fee_npr: float
    delivery_fee_crossed_npr: float
    handling_fee_npr: float
    convenience_fee_npr: float
    convenience_fee_crossed_npr: float
    to_pay_npr: float
    total_savings_npr: float
    free_delivery_unlocked: bool
    amount_to_unlock_next_offer_npr: float


class CartQuoteResponse(BaseModel):
    currency: str = "NPR"
    currency_symbol: str = "रू."
    eta_banner: str
    items: List[Dict[str, Any]]
    bill_summary: BillSummary
    upsell_items: List[Dict[str, Any]]
    saved_addresses: List[SavedAddress]
    payment_options: List[Dict[str, Any]]


@router.post("/quote", response_model=CartQuoteResponse)
def quote_cart(
    items: List[CartItemInput],
    schedule_slot: Optional[str] = Query(default=None),
) -> CartQuoteResponse:
    enriched_items: List[Dict[str, Any]] = []
    item_total = 0.0
    mrp_total = 0.0

    for item in items:
        qty = max(0, item.quantity)
        if qty == 0:
            continue
        line_total = round(item.unit_price_npr * qty, 2)
        line_mrp = round(max(item.mrp_npr, item.unit_price_npr) * qty, 2)
        item_total += line_total
        mrp_total += line_mrp
        enriched_items.append(
            {
                "product_id": item.product_id,
                "name": item.name,
                "unit_label": item.unit_label,
                "quantity": qty,
                "unit_price_npr": item.unit_price_npr,
                "mrp_npr": item.mrp_npr,
                "line_total_npr": line_total,
                "tag": item.tag,
            }
        )

    item_total = round(item_total, 2)
    mrp_total = round(mrp_total, 2)

    delivery_crossed = 35.0
    free_delivery_unlocked = item_total >= 99.0
    delivery_fee = 0.0 if free_delivery_unlocked else delivery_crossed

    handling_fee = 5.0 if item_total > 0 else 0.0
    convenience_crossed = 19.0
    convenience_fee = 0.0

    to_pay = round(item_total + delivery_fee + handling_fee + convenience_fee, 2)
    savings = round(
        max(0.0, mrp_total - item_total)
        + (delivery_crossed if free_delivery_unlocked else 0.0)
        + (convenience_crossed if item_total > 0 else 0.0),
        2,
    )

    upsell_items = [
        {
            "id": "upsell-1",
            "badge": "select",
            "name": "Bauli Moonfils Croissants Choco Cream",
            "unit_label": "45 g",
            "price_npr": 22.0,
            "mrp_npr": 25.0,
            "eta_minutes": 13,
        },
        {
            "id": "upsell-2",
            "name": "Parle Hide & Seek Choco Chip Cookies",
            "unit_label": "100 g",
            "price_npr": 25.0,
            "mrp_npr": 30.0,
            "eta_minutes": 14,
        },
        {
            "id": "upsell-3",
            "name": "Lays American Cream & Onion",
            "unit_label": "48 g",
            "price_npr": 21.0,
            "mrp_npr": 25.0,
            "eta_minutes": 14,
        },
    ]

    saved_addresses = [
        SavedAddress(
            id="addr-work",
            label="Work",
            line="Local pickup / ward delivery point (replace with user saved address)",
            distance_km=0.14,
            eta_minutes=14,
        ),
        SavedAddress(
            id="addr-other",
            label="Other",
            line="Secondary Nepal municipality / district drop-off",
            distance_km=16.5,
            eta_minutes=25,
        ),
    ]

    payment_options = [
        {"id": "upi_intent", "label": "UPI App Intent (GPay / eSewa / Khalti)", "enabled": True},
        {"id": "cod", "label": "Cash on Delivery", "enabled": True},
        {"id": "wallet_stub", "label": "Wallet Cashback Offer (Locked)", "enabled": False},
    ]

    banner = (
        f"Scheduled for {schedule_slot}"
        if schedule_slot
        else f"Delivering in {12 if item_total > 0 else 15} mins"
    )

    return CartQuoteResponse(
        eta_banner=banner,
        items=enriched_items,
        bill_summary=BillSummary(
            item_total_npr=item_total,
            mrp_total_npr=mrp_total,
            delivery_fee_npr=delivery_fee,
            delivery_fee_crossed_npr=delivery_crossed,
            handling_fee_npr=handling_fee,
            convenience_fee_npr=convenience_fee,
            convenience_fee_crossed_npr=convenience_crossed,
            to_pay_npr=to_pay,
            total_savings_npr=savings,
            free_delivery_unlocked=free_delivery_unlocked,
            amount_to_unlock_next_offer_npr=max(0.0, round(188.0 - item_total, 2)),
        ),
        upsell_items=upsell_items,
        saved_addresses=saved_addresses,
        payment_options=payment_options,
    )


@router.get("/buy-again")
def buy_again(
    category: str = Query(default="All Items"),
    phone: Optional[str] = Query(default=None),
) -> Dict[str, Any]:
    items = [
        {
            "id": "ba-1",
            "category": "Snacks & Drinks",
            "name": "Lay's American Cream & Onion",
            "unit_label": "48 g",
            "price_npr": 21.0,
            "mrp_npr": 25.0,
            "discount_label": "₹4 OFF",
            "variant": "Cream & Onion",
        },
        {
            "id": "ba-2",
            "category": "Sweets & Chocolates",
            "name": "UNIBIC Plum Cake | Delight In Every Bite",
            "unit_label": "330 g",
            "price_npr": 145.0,
            "mrp_npr": 220.0,
            "discount_label": "₹75 OFF",
            "variant": "Contains Egg",
        },
        {
            "id": "ba-3",
            "category": "Snacks & Drinks",
            "name": "Britannia Marie Gold Biscuits",
            "unit_label": "162 g",
            "price_npr": 15.0,
            "mrp_npr": 20.0,
            "discount_label": "₹5 OFF",
            "variant": "Plain",
        },
        {
            "id": "ba-4",
            "category": "Zepto Cafe",
            "name": "Hot Chocolate",
            "unit_label": "250 ml",
            "price_npr": 81.0,
            "mrp_npr": 179.0,
            "discount_label": "₹98 OFF",
            "variant": "Cafe",
        },
    ]

    categories = [
        "All Items",
        "Zepto Cafe",
        "Snacks & Drinks",
        "Dairy Products",
        "Sweets & Chocolates",
    ]

    filtered = (
        items
        if category == "All Items"
        else [i for i in items if i["category"].lower() == category.lower()]
    )

    return {
        "phone_filter": phone,
        "categories": categories,
        "active_category": category,
        "items": filtered,
        "suggested": [
            {"id": "sug-1", "name": "Coconut Small", "unit_label": "300 g", "price_npr": 33.0, "mrp_npr": 65.0},
            {"id": "sug-2", "name": "Plain Maggi", "unit_label": "250 g", "price_npr": 49.0, "mrp_npr": 50.0},
        ],
    }
