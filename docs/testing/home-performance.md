# Home performance acceptance

This procedure measures the Home surface, not the entire EdgeZ process. Do not mix development and public release results. Do not change permissions, disable Android navigation, clear app data or overwrite a concurrent test build.

## Record the environment

- Exact engine version, version code and APK SHA-256; installed Home package version.
- Android version, device model, refresh rate, power mode and configured Home density.
- Number of launchable apps, favorites, widgets and enabled optional packages, without recording app or account names.
- Whether the accessibility service and Home provider are already ready.

## Scenarios

| Scenario | Measurement |
|---|---|
| First Home after normal service initialization | Request to visible populated, selectable Home |
| Warm Home from another app | Home request to visible populated, selectable Home |
| First alphabet opening | Gesture start to usable alphabet rows |
| Continuous alphabet scrolling | Frame durations and missed deadlines over a defined scroll interval |
| Return after lock/unlock | Time to usable Home, recovery/error outcome |

Use at least 20 repetitions per opening scenario where feasible. Report median, p95, sample count and failures (including unavailable or stuck states). Report cold initialization separately from warm opening. Do not drop failed runs from the reliability denominator.

Prefer existing Home readiness diagnostics, correlated with a timestamped screen recording or a repeatable camera-based timing method. A rendered loading indicator or cached busy panel is not an input-ready Home. Avoid UIAutomator dumps during timings: on some devices they can temporarily disrupt third-party accessibility services.

## Non-invasive ADB evidence

With the target device already authorized, these commands read version and frame diagnostics:

```sh
adb -d shell dumpsys package dev.edgez
adb -d shell dumpsys gfxinfo dev.edgez
```

Record only relevant numeric fields. The latter is process-wide and can include Settings, other presentations and earlier frames; do not report its aggregate jank or percentiles as Home-only results. If using a frame trace, isolate the Home window and the precise measurement interval. Activity launch time alone does not measure usable Home.

Do not upload raw logs, recordings, private configuration or device identifiers. Capture public demo media separately, using a synthetic configuration and explicitly labeled build.

## Result template

| Build / device | Scenario | Samples | Median | p95 | Failures |
|---|---|---:|---:|---:|---:|
| Not measured | Warm Home | — | — | — | — |

Provisional engineering targets: warm request-to-usable Home below 100 ms median, no stuck loading or recovery loops, and scrolling appropriate to the device's refresh rate. These are targets, not verified claims. Release acceptance also requires working recovery and stable behavior across repeated openings.
