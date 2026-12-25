package com.bibgg.recordo.ui.zepto

/**
 * Distinct UI/UX layer inspired by Zepto / Blinkit / Swiggy Instamart / Flipkart
 * quick-commerce flows, tailored for Recordo's merchant-pickup & resale model.
 */
data class RecordoThemeTokens(
    val brandName: String = "Recordo",
    val primaryHex: String = "#0F766E",     // Teal (distinct from Zepto/Blinkit clones)
    val accentHex: String = "#EA580C",      // Warm merchant-pickup orange
    val surfaceHex: String = "#F8FAFC",
    val cardBorderHex: String = "#E2E8F0"
)

data class MerchantPickupCardUi(
    val merchantId: String,
    val shopName: String,
    val areaLabel: String,
    val pickupEtaMinutes: Int,
    val commissionPct: Double,
    val itemsCount: Int
)

data class CheckoutFlowState(
    val selectedTabId: String = "home",
    val scheduleSlot: String? = null,
    val tipNpr: Double = 0.0,
    val paymentMethod: String = "COD", // COD | UPI_INTENT | WALLET_STUB
    val deliveryMode: String = "MERCHANT_PICKUP",
    val activeMerchant: MerchantPickupCardUi? = null
)
