package com.metrolist.shared.analytics

import com.metrolist.shared.BuildConfig
import com.metrolist.shared.network.sharedOkHttpClient
import com.metrolist.shared.settings.Settings
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.put
import kotlinx.serialization.json.putJsonObject
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import java.util.UUID

/** Anonymous once-a-day "app_active" event to PostHog, so active installs can be counted. */
object UsagePing {
    // Public PostHog project key (phc_...); blank disables the ping.
    private const val POSTHOG_KEY = ""
    private const val POSTHOG_URL = "https://us.i.posthog.com/i/v0/e/"

    internal fun shouldPing(
        enabled: Boolean,
        lastDay: Long,
        today: Long,
    ): Boolean = enabled && lastDay != today

    suspend fun sendIfDue(platform: String) {
        val settings = Settings.shared
        val today = System.currentTimeMillis() / 86_400_000L
        if (POSTHOG_KEY.isEmpty() || !shouldPing(settings.usageStatsEnabled, settings.lastUsagePingDay, today)) return
        val installId = settings.usageInstallId.ifEmpty { UUID.randomUUID().toString().also { settings.usageInstallId = it } }
        val body =
            buildJsonObject {
                put("api_key", POSTHOG_KEY)
                put("event", "app_active")
                put("distinct_id", installId)
                putJsonObject("properties") {
                    put("version", BuildConfig.APP_VERSION)
                    put("platform", platform)
                    put("\$process_person_profile", false)
                }
            }.toString()
        val request =
            Request
                .Builder()
                .url(POSTHOG_URL)
                .post(body.toRequestBody("application/json".toMediaType()))
                .build()
        val sent =
            withContext(Dispatchers.IO) {
                runCatching { sharedOkHttpClient.newCall(request).execute().use { it.isSuccessful } }.getOrDefault(false)
            }
        if (sent) settings.lastUsagePingDay = today
    }
}
