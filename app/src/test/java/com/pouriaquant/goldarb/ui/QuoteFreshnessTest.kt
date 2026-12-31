// Copyright (c) 2026 Pouria Jamali
package com.pouriaquant.goldarb.ui

import java.time.Instant
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class QuoteFreshnessTest {
    private val sampledAt = Instant.parse("2026-01-01T00:00:00Z")

    @Test fun aQuoteExpiresWithoutAnotherSample() {
        assertTrue(quoteIsCurrent(sampledAt.toString(), sampledAt.plusSeconds(120)))
        assertFalse(quoteIsCurrent(sampledAt.toString(), sampledAt.plusSeconds(120).plusNanos(1)))
    }

    @Test fun unknownAndFutureTimesNeverQualify() {
        assertFalse(quoteIsCurrent(null, sampledAt))
        assertFalse(quoteIsCurrent("unknown", sampledAt))
        assertFalse(quoteIsCurrent(sampledAt.plusMillis(1).toString(), sampledAt))
    }
}
