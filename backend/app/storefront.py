from __future__ import annotations

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Query
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/v1/storefront", tags=["storefront"])


class StoreTab(BaseModel):
    id: str
    label: str
    badge: Optional[str] = None
    eta_minutes: int = 15


class LocationInfo(BaseModel):
    label: str = "Home"
    address: str = "Kathmandu Valley, Nepal"
    distance_meters: Optional[int] = None
    district: Optional[str] = None
    municipality: Optional[str] = None
    ward: Optional[int] = None


class CartSummary(BaseModel):
    items_count: int = 0
    subtotal_npr: float = 0.0
    free_delivery_threshold_npr: float = 199.0
    free_delivery_unlocked: bool = False
    saved_amount_npr: float = 0.0


class StorefrontResponse(BaseModel):
    currency: str = "NPR"
    currency_symbol: str = "रू."
    active_tab: str
    tabs: List[StoreTab]
    location: LocationInfo
    cart_summary: CartSummary
    trending_searches: List[str]
    categories: List[Dict[str, Any]]
    banners: List[Dict[str, Any]]


@router.get("", response_model=StorefrontResponse)
def get_storefront(
    tab: str = Query(default="home", description="home | select | super_mall | cafe"),
    district: Optional[str] = None,
    municipality: Optional[str] = None,
    ward: Optional[int] = None,
    subtotal_npr: float = Query(default=0.0, ge=0),
    items_count: int = Query(default=0, ge=0),
) -> StorefrontResponse:
    tabs = [
        StoreTab(id="home", label="recordo", eta_minutes=15),
        StoreTab(id="select", label="Select", badge="NEW", eta_minutes=20),
        StoreTab(id="super_mall", label="Super Mall", eta_minutes=25),
        StoreTab(id="cafe", label="Café", eta_minutes=12),
    ]

    threshold = 199.0
    unlocked = subtotal_npr >= threshold if items_count > 0 else False
    saved_estimate = round(subtotal_npr * 0.08, 2) if items_count > 0 else 0.0

    categories_by_tab: Dict[str, List[Dict[str, Any]]] = {
        "home": [
            {"id": "fruits-veg", "name": "Fruits & Vegetables", "tag": "Fresh"},
            {"id": "dairy-eggs", "name": "Dairy, Bread & Eggs", "tag": "Daily"},
            {"id": "atta-rice", "name": "Atta, Rice & Dal", "tag": "Pantry"},
            {"id": "snacks", "name": "Chips, Namkeen & Snacks", "tag": "Saver"},
            {"id": "beverages", "name": "Cold Drinks & Juices", "tag": "Chilled"},
            {"id": "masala", "name": "Masala & Spices", "tag": "Local"},
        ],
        "select": [
            {"id": "organic-honey", "name": "Raw & White Honey", "tag": "Select"},
            {"id": "herbal-drinks", "name": "Herbal Energy & Tea", "tag": "No Sugar"},
            {"id": "fruit-leather", "name": "Dehydrated Fruit Leather", "tag": "Craft"},
        ],
        "super_mall": [
            {"id": "electronics", "name": "Cables, Audio & Accessories", "tag": "Deals"},
            {"id": "home-utility", "name": "Kitchen & Home Utility", "tag": "Value"},
            {"id": "personal-care", "name": "Grooming & Care", "tag": "Top"},
        ],
        "cafe": [
            {"id": "tea-coffee", "name": "Masala Chiya & Coffee", "tag": "Hot"},
            {"id": "bakery", "name": "Biscuits & Bakery", "tag": "Fresh"},
            {"id": "quick-bites", "name": "Momos & Quick Bites", "tag": "12m"},
        ],
    }

    banners = [
        {
            "id": "free-del-npr",
            "title": "Free delivery on orders above रू. 199",
            "subtitle": "Nepal-first quick commerce clone scaffold",
            "cta": "Shop Now",
        },
        {
            "id": "reorder-fast",
            "title": "Buy Again in 1 tap",
            "subtitle": "Reorder using phone + order history",
            "cta": "View History",
        },
    ]

    address_parts = [p for p in [municipality, f"Ward {ward}" if ward else None, district] if p]
    location = LocationInfo(
        label="Saved Area" if address_parts else "Default",
        address=", ".join(address_parts) if address_parts else "Select Nepal district, municipality & ward",
        district=district,
        municipality=municipality,
        ward=ward,
    )

    return StorefrontResponse(
        active_tab=tab if tab in categories_by_tab else "home",
        tabs=tabs,
        location=location,
        cart_summary=CartSummary(
            items_count=items_count,
            subtotal_npr=subtotal_npr,
            free_delivery_threshold_npr=threshold,
            free_delivery_unlocked=unlocked,
            saved_amount_npr=saved_estimate,
        ),
        trending_searches=[
            "Local Rice",
            "Milk & Curd",
            "Instant Noodles",
            "Cold Drinks",
            "Dry Fruits",
        ],
        categories=categories_by_tab.get(tab, categories_by_tab["home"]),
        banners=banners,
    )


@router.get("/search/suggestions")
def search_suggestions(q: str = Query(default="", max_length=80)) -> Dict[str, Any]:
    catalog_hints = [
        "Basmati Rice",
        "Mustard Oil",
        "Farm Eggs",
        "Paneer",
        "Green Tea",
        "Fruit Leather",
        "Energy Drink",
        "Biscuits",
        "Dishwash Gel",
        "Tissue Roll",
    ]
    query_clean = q.strip().lower()
    matches = [item for item in catalog_hints if query_clean in item.lower()] if query_clean else catalog_hints[:5]
    return {"query": q, "suggestions": matches}
