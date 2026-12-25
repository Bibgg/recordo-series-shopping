package com.bibgg.recordo.ui.zepto

/**
 * Scaffolded data models mirroring the Zepto-style quick-commerce UX
 * (tabs, category grid, buy-again filter, sticky cart bar & location picker).
 * Safe to modify or remove once the feat/zepto-ux-clone branch is evaluated.
 */
data class StoreTabUi(
    val id: String,
    val label: String,
    val etaMinutes: Int,
    val badge: String? = null
)

data class CategoryTileUi(
    val id: String,
    val name: String,
    val tag: String? = null
)

data class CartBarUi(
    val itemsCount: Int,
    val subtotalNpr: Double,
    val freeDeliveryThresholdNpr: Double = 199.0,
    val savedAmountNpr: Double = 0.0
) {
    val freeDeliveryUnlocked: Boolean
        get() = itemsCount > 0 && subtotalNpr >= freeDeliveryThresholdNpr
}

data class LocationPickerUi(
    val label: String,
    val address: String,
    val distanceMeters: Int? = null,
    val district: String? = null,
    val municipality: String? = null,
    val ward: Int? = null
)

data class ZeptoStorefrontUiState(
    val activeTabId: String = "home",
    val tabs: List<StoreTabUi> = listOf(
        StoreTabUi("home", "recordo", 15),
        StoreTabUi("select", "Select", 20, "NEW"),
        StoreTabUi("super_mall", "Super Mall", 25),
        StoreTabUi("cafe", "Café", 12)
    ),
    val searchQuery: String = "",
    val trendingSearches: List<String> = listOf(
        "Local Rice",
        "Milk & Curd",
        "Instant Noodles",
        "Cold Drinks"
    ),
    val buyAgainOnly: Boolean = false,
    val categories: List<CategoryTileUi> = emptyList(),
    val location: LocationPickerUi = LocationPickerUi(
        label = "Home",
        address = "Select district, municipality & ward"
    ),
    val cart: CartBarUi = CartBarUi(itemsCount = 0, subtotalNpr = 0.0)
)
