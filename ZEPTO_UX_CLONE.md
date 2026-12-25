# Zepto-Style UX Clone Scaffold (`feat/zepto-ux-clone`)

यह ब्रांच [Bibgg/recordo-series-shopping](https://github.com/Bibgg/recordo-series-shopping) में Zepto-जैसा quick-commerce UX और missing API contracts जोड़ने के लिए बनाई गई है, ताकि बाद में आसानी से हटाया या मॉडिफाई किया जा सके।

## क्या जोड़ा गया है
1. **Backend (`backend/app/storefront.py`)**
   - `GET /api/v1/storefront` — multi-tab storefront (`recordo`, `Select`, `Super Mall`, `Café`), ETA, categories, banners, Nepal location fields, और `cart_summary` (free delivery threshold `रू. 199`).
   - `GET /api/v1/storefront/search/suggestions` — trending/autocomplete suggestions।
2. **Android Scaffold (`android/app/src/main/java/com/bibgg/recordo/ui/zepto/ZeptoStorefrontModels.kt`)**
   - `StoreTabUi`, `CategoryTileUi`, `CartBarUi`, `LocationPickerUi`, `ZeptoStorefrontUiState`।

## अगला कदम (Wiring)
- `backend/app/main.py` में `storefront.router` को `app.include_router(...)` से जोड़ें।
- `GET /api/v1/buy-again` endpoint जोड़ें जो पिछले orders से repeat items लौटाए।
- Android में `[- 1 +]` stepper, sticky bottom cart bar, और Location BottomSheet को `ZeptoStorefrontUiState` से कनेक्ट करें।
