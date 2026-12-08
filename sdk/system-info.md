# SDK system information (P31b)

Request.system contains only explicitly granted topics. Each has status (available/partial/unavailable/permission_required), timestampMs (Unix epoch milliseconds), values (typed scalar map), records (bounded array), count, offset, truncated. Missing values are omitted, not invented; check status and field existence. Every topic uses sdk.system.<topic>; subscribing to kernel.system.<topic> requires that same grant. Events contain status, timestampMs and count; read current snapshot in request.system[topic]. Snapshots are cached briefly in memory and provided only during actual callbacks. No polling/listeners without a subscriber; when subscribed, Android callbacks are coalesced to 500 ms and time/audio/resources/health or unsupported listener fallbacks sample at 5 s. System reads use a 2 s await budget per provider with no overlapping outstanding read of the same topic; blocking OS calls may finish later, never publish unapproved results. No query text or data logged. All SDK providers stop on lock/revoke/unload.

| Topic | Values / units | Record inventory / source |
|---|---|---|
| device | manufacturer, brand, model, androidVersion, apiLevel, securityPatch, abis, logicalCpuCount | Build/Runtime; no serial, fingerprint or IMEI |
| time | epochMs, elapsedMs, timezone, utcOffsetMinutes, locale, is24Hour | SystemClock, locale/timezone settings |
| display | widthPx, heightPx, rotation (Android 0–3), density, refreshHz, brightnessRaw, brightnessMode, interactive, locked, deviceSecure | Display, Settings.System, PowerManager, KeyguardManager |
| power | batteryPercent, statusCode, pluggedCode, healthCode, temperatureC, voltageMv, currentUa, averageCurrentUa, chargeUah, energyNwh, capacityPercent, charging, powerSave, thermalStatus (API29+), interactive | BatteryManager sticky broadcast/property, PowerManager; optional readings omitted |
| audio | media/call/ring/system/notification/alarm Volume, Min, Max, Muted; musicActive, ringerMode, outputTypes, volumeFixed | AudioManager; stream indices, Android type constants; no track names or recordings |
| resources | ramTotalBytes, ramAvailableBytes, ramLow, ramThresholdBytes, internalTotalBytes, internalFreeBytes, hostHeapUsedBytes, hostHeapLimitBytes, uptimeMs | ActivityManager, StatFs, Runtime; aggregate device/internal partition, host heap only |
| network | connected, validated, internetCapability, metered, transports, downstreamKbps, upstreamKbps | ConnectivityManager; normal ACCESS_NETWORK_STATE permission, estimates not actual throughput; no SSID/IP/MAC |
| input | externalKeyboards (API29+), deviceCount | name, external (API29+), sources, keyboardType, vendorId, productId; nonvirtual device inventory, no unique descriptors |
| foreground | package, bestEffort | package-only accessibility window-state event; not security boundary, no private text or history; may be unavailable |
| apps | launchableCount | package, label for launchable activities visible to host; no all-package permission |
| sensors | sensorCount | type, stringType, name, vendor, maxRange, resolution, powerMa, minDelayUs, reportingMode, wakeUp; Android sensor-specific units |
| sensor-readings | activeSensors | type, stringType, elapsedMs (sensor monotonic timestamp), accuracy, x/y/z/w; accelerometer, gyro, light, proximity, pressure, magnetic field, rotation vector if supported; only explicit subscription starts sampling (~5 Hz requested, SDK event coalesced); no health/body/step/mic sensors |
| health | accessibilityConnected, activePlugins, registeredCommands, overlayCount, safeMode | kernel state |

For Android numeric codes and sensor-specific units see [BatteryManager](https://developer.android.com/reference/android/os/BatteryManager), [PowerManager](https://developer.android.com/reference/android/os/PowerManager), [AudioManager](https://developer.android.com/reference/android/media/AudioManager), [InputDevice](https://developer.android.com/reference/android/view/InputDevice), [Sensor](https://developer.android.com/reference/android/hardware/Sensor), [SensorEvent](https://developer.android.com/reference/android/hardware/SensorEvent), [ConnectivityManager](https://developer.android.com/reference/android/net/ConnectivityManager). Provider availability depends on firmware/API/OS permissions. No hidden APIs or unrestricted dumps.

Large inventories default to 16 records. Request a page during activate/command (one per callback, offset 0–4096, limit 1–64). The next event is kernel.system.page, args.topic/offset; request.system[topic] contains page. Use count, offset, records.length and truncated. At most 4 KiB/category and 20 KiB total snapshot payload; shrink pages if partial. No unapproved topic query or event recursion. SDK total wire limit 64 KiB also includes storage/arguments. On API28 external-device classification unavailable; external hotkeys pass-through instead of calling newer API.

Example: [system-monitor.js](examples/system-monitor.js). Needs sdk.runtime, sdk.system.power, sdk.system.display, sdk.events.viewport, sdk.overlay; no network or other data grants. Optional future providers for notifications/media session content, camera, audio spectrum, preview/screen, location and other sensitive data require separately justified OS permission, explicit capability and user consent; not included by default. System info read-only. Package installation P32, developer CLI P33.

Explicit presentation catalog requests may use contacts or shortcuts. Contacts require both sdk.system.contacts and the user-granted Android READ_CONTACTS permission; no ambient snapshot or subscription, no persistent cache. Shortcut discovery requires sdk.system.shortcuts and Android LauncherApps host permission. Only user-selected public shortcut launches or dialer handoffs occur. State keys beginning presentation. are volatile and cleared on presentation close.

On hosts supporting the current catalog contract, app rows may include originalLabel for a renamed app; recentDays (0–30, prefix app-only catalog) moves recent installs to the end of # without exposing installation times. Public shortcut discovery uses a presentation-owned, bounded native cache with a 5-second reuse TTL and no persistent storage. The cache is discarded when switching away from shortcut catalogs or closing/revoking the presentation. Contacts remain uncached. Notification-only live catalogs receive coalesced metadata invalidations only while open.

Charge remaining is microamp-hours (chargeUah / 1000 = mAh), not
battery current (currentUa / 1000 = mA). Voltage is mV; energy is nWh.
The current provider does not expose a time-to-full estimate. Missing
Android readings must remain unavailable, not zero or guessed.
