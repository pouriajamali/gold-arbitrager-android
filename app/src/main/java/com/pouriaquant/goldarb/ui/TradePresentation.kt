// Copyright (c) 2026 Pouria Jamali
package com.pouriaquant.goldarb.ui

internal data class DisplayTrade(
    val id: String,
    val signalId: String,
    val venueId: String,
    val side: String,
    val quantity: Double,
    val unit: String,
    val totalToman: Double,
    val occurredAt: String,
)

internal enum class TradeSide(val label: String) {
    BUY("خرید"), SELL("فروش"), UNKNOWN("نامشخص")
}

internal fun tradeSide(raw: String): TradeSide = when (raw) {
    "buy" -> TradeSide.BUY
    "sell" -> TradeSide.SELL
    else -> TradeSide.UNKNOWN
}

internal sealed interface TradeSummary {
    data object Empty : TradeSummary
    data object UnknownSide : TradeSummary
    data class Known(val buy: DisplayTrade?, val sell: DisplayTrade?) : TradeSummary
}

internal fun latestTradeSummary(trades: List<DisplayTrade>): TradeSummary {
    val latest = trades.groupBy { it.signalId }.values.maxByOrNull { group ->
        group.maxOf { it.occurredAt }
    } ?: return TradeSummary.Empty
    // Keep the newest group visible even if an upstream side is unrecognized.
    if (latest.any { tradeSide(it.side) == TradeSide.UNKNOWN }) return TradeSummary.UnknownSide
    return TradeSummary.Known(
        buy = latest.firstOrNull { tradeSide(it.side) == TradeSide.BUY },
        sell = latest.firstOrNull { tradeSide(it.side) == TradeSide.SELL },
    )
}
