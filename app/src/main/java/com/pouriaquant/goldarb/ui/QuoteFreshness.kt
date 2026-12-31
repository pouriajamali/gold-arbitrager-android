// Copyright (c) 2026 Pouria Jamali
package com.pouriaquant.goldarb.ui

import java.time.Duration
import java.time.Instant
import java.time.format.DateTimeParseException

internal fun parseObservationTime(value: String?): Instant? {
    if (value == null) return null
    return try {
        Instant.parse(value)
    } catch (_: DateTimeParseException) {
        null
    }
}

internal fun observationIsCurrent(observedAt: Instant?, now: Instant, maximumAge: Duration): Boolean {
    if (observedAt == null || observedAt.isAfter(now)) return false
    return Duration.between(observedAt, now) <= maximumAge
}

internal fun quoteIsCurrent(timestamp: String?, now: Instant): Boolean =
    observationIsCurrent(parseObservationTime(timestamp), now, Duration.ofSeconds(120))
