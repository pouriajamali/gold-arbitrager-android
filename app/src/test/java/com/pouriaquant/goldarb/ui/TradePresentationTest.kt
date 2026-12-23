// Copyright (c) 2026 Pouria Jamali
package com.pouriaquant.goldarb.ui

import org.junit.Assert.assertEquals
import org.junit.Test

class TradePresentationTest {
    private fun row(side: String, group: String = "a", time: String = "10:00") =
        DisplayTrade("$group-$side", group, "test", side, 1.0, "unit", 10.0, time)

    @Test fun emptyHistory() {
        assertEquals(TradeSummary.Empty, latestTradeSummary(emptyList()))
    }

    @Test fun unrecognizedSideDoesNotLookLikeASale() {
        for (unknown in listOf("", "unknown", "BUY", "sell ")) {
            assertEquals(TradeSide.UNKNOWN, tradeSide(unknown))
            assertEquals(TradeSummary.UnknownSide, latestTradeSummary(listOf(row(unknown))))
        }
    }

    @Test fun oneSidedTradesStayOpen() {
        val buy = row("buy")
        val sell = row("sell")
        assertEquals(TradeSummary.Known(buy, null), latestTradeSummary(listOf(buy)))
        assertEquals(TradeSummary.Known(null, sell), latestTradeSummary(listOf(sell)))
    }

    @Test fun validPairKeepsBothLegsRegardlessOfOrder() {
        val buy = row("buy")
        val sell = row("sell")
        assertEquals(TradeSummary.Known(buy, sell), latestTradeSummary(listOf(sell, buy)))
    }

    @Test fun mixedUnknownGroupDoesNotReportCompletion() {
        assertEquals(TradeSummary.UnknownSide, latestTradeSummary(listOf(row("buy"), row("sell"), row("?"))))
    }

    @Test fun newerUnknownGroupDoesNotFallBackToOlderPair() {
        val newer = row("?", "b", "11:00")
        assertEquals(TradeSummary.UnknownSide, latestTradeSummary(listOf(newer, row("sell"), row("buy"))))
    }
}
