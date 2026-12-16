package com.metrolist.shared.analytics

import kotlin.test.Test
import kotlin.test.assertFalse
import kotlin.test.assertTrue

class UsagePingTest {
    @Test
    fun pingsOncePerDayOnlyWhenEnabled() {
        assertTrue(UsagePing.shouldPing(enabled = true, lastDay = 0L, today = 20_000L))
        assertFalse(UsagePing.shouldPing(enabled = true, lastDay = 20_000L, today = 20_000L))
        assertFalse(UsagePing.shouldPing(enabled = false, lastDay = 0L, today = 20_000L))
    }
}
