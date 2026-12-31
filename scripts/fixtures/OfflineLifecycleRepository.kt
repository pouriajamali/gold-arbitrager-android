// Copyright (c) 2026 Pouria Jamali
package com.pouriaquant.goldarb.data

import java.time.Instant

internal class OfflineLifecycleRepository : MarketRepository {
    private var delivered = false

    override fun refresh(): MarketSnapshot {
        val now = Instant.now().toString()
        if (delivered) {
            return MarketSnapshot(emptyList(), now, emptyList(), assetFeedAvailable = false)
        }
        delivered = true
        return MarketSnapshot(
            quotes = emptyList(),
            receivedAt = now,
            failedVenueNames = emptyList(),
            serverConnected = true,
            assetTrades = listOf(AssetTrade("trade", "cycle", "usdt", "demo", "unrecognized", 1.0, "USDT", 100.0, now)),
            assetVenueQuotes = listOf(AssetVenueQuote("usdt", "demo", "نمونه محلی", 101.0, 99.0, "USDT", now, true)),
            assetFeedAvailable = true,
        )
    }

    override fun updateMinimumProfitRate(rate: Double, token: String, market: String): ServerStrategyState = unsupported()
    override fun account(token: String): AccountUser? = unsupported()
    override fun login(identifier: String, password: String): AuthSession = unsupported()
    override fun register(username: String, email: String, displayName: String, password: String): AuthSession = unsupported()
    override fun updateProfile(token: String, displayName: String, phone: String): AccountUser = unsupported()
    override fun logout(token: String): Unit = unsupported()

    private fun unsupported(): Nothing = error("Account operations are unavailable in the offline fixture")
}
