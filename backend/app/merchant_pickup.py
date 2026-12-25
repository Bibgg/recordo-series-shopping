from __future__ import annotations

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Query
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/v1/merchant-pickup", tags=["merchant-pickup"])


class MerchantSource(BaseModel):
    id: str
    shop_name: str
    area: str
    district: str
    municipality: str
    ward: Optional[int] = None
    pickup_eta_minutes: int = 15
    commission_pct: float = 8.0
    verified: bool = True


class PickupOrderRequest(BaseModel):
    merchant_id: str
    buyer_phone: str
    items: List[Dict[str, Any]] = Field(default_factory=list)
    delivery_note: Optional[str] = None


_MERCHANTS: List[MerchantSource] = [
    MerchantSource(
        id="shop-01",
        shop_name="Annapurna Kirana & Provision",
        area="Main Bazaar",
        district="Baglung",
        municipality="Baglung Municipality",
        ward=4,
        pickup_eta_minutes=12,
        commission_pct=7.5,
    ),
    MerchantSource(
        id="shop-02",
        shop_name="Dhamja Agro & Dairy Hub",
        area="Dhamja Chowk",
        district="Baglung",
        municipality="Dhorpatan / Doheri Belt",
        ward=2,
        pickup_eta_minutes=18,
        commission_pct=6.0,
    ),
]


@router.get("/shops")
def list_pickup_shops(district: Optional[str] = Query(default=None)) -> Dict[str, Any]:
    shops = (
        [s for s in _MERCHANTS if s.district.lower() == district.lower()]
        if district
        else _MERCHANTS
    )
    return {
        "model": "merchant_pickup_and_resell",
        "description": "Pick up stock from local shopkeepers and deliver to buyers with transparent margin.",
        "shops": [s.model_dump() for s in shops],
    }


@router.post("/orders")
def create_pickup_order(payload: PickupOrderRequest) -> Dict[str, Any]:
    merchant = next((s for s in _MERCHANTS if s.id == payload.merchant_id), None)
    if not merchant:
        return {"ok": False, "error": "Merchant not found", "merchant_id": payload.merchant_id}

    subtotal = sum(
        float(i.get("unit_price_npr", 0)) * int(i.get("quantity", 1))
        for i in payload.items
    )
    merchant_payout = round(subtotal * (1 - merchant.commission_pct / 100.0), 2)
    platform_margin = round(subtotal - merchant_payout, 2)

    return {
        "ok": True,
        "status": "PICKUP_ASSIGNED",
        "merchant": merchant.model_dump(),
        "buyer_phone": payload.buyer_phone,
        "subtotal_npr": round(subtotal, 2),
        "merchant_payout_npr": merchant_payout,
        "platform_margin_npr": platform_margin,
        "delivery_note": payload.delivery_note,
    }
