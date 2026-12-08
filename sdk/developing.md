# Develop an EdgeZ plugin

SDK ABI v1. A plugin is one JavaScript script evaluated in a fresh QuickJS context on each callback. The Android host owns permissions, resource cleanup and the command registry. Build tooling works locally and never connects to Android or executes the plugin.

Before using Android functionality or another plugin, read [Android access, permissions, commands and dependencies](android-access.md). For UI construction see [interfaces](interfaces.md) and [CSS coverage](appearance.md).

## Quick start

From the SDK directory (or use python3 sdk/edgez.py from the engine root),
create a visible JS panel and build the final archive:

```sh
python3 edgez.py create my-panel --id plugin-my-panel --template panel
python3 edgez.py package my-panel --out my-panel.edgez
```

No Android SDK, Gradle, NDK, storage grant or runtime dependencies are
needed to author this example. In the app, Plugins → Add plugins → Import ZIP;
review and enable, then Use plugin → Open floating panel. The engine
registers the reserved open-panel action automatically. Say hello changes
the panel text; it never touches the device's system data.

Use --lang ts for typed source after installing the compiler, or the default
hello template for a small storage/command example. The package command
is exactly build + deterministic pack without a temporary distribution
directory visible to the author; output refuses overwrite unless --replace
is explicit. Use build/dev when you want a linkable folder instead.
See [publishing](publishing.md) for making a plugin visible in EdgeZ.


Requirements: Python 3.10+ and Node.js 20+ (JS syntax check and TS compiler). For TypeScript only, install the pinned build-time dependency from the SDK directory:

~~~sh
npm ci --ignore-scripts --prefix tooling
~~~

Create a project with an ID in the plugin- namespace. Choose a license for your own original work; the default UNLICENSED does not assert permission to redistribute it. The SDK templates are MIT-licensed; preserve the included template notice in the generated README when distributing substantial portions of that code. See [SDK license](LICENSE).

~~~sh
python3 edgez.py create my-plugin --id plugin-my-plugin --lang ts
python3 edgez.py build my-plugin --out my-plugin-dist
python3 edgez.py pack my-plugin-dist --out my-plugin.edgez
python3 edgez.py validate my-plugin.edgez
~~~

Use --lang js for plain JavaScript with no compiler installation. Each build writes a fresh distribution folder; choose a different --out for the next build. Pack refuses overwrite unless you explicitly add --replace. Output includes ID, version, SHA-256, requested capabilities, commands and dependencies. Archives use deterministic sorted stored ZIP entries, fixed timestamp and permissions; identical distribution contents produce identical CLI ZIP bytes. Android folder import may encode ZIP metadata differently, so approve the digest actually displayed by Android.

## Project layout

~~~text
my-plugin/
    manifest.json
    README.md
    src/
        main.ts
    assets/             optional, only admitted formats
    styles.css          optional
    effect.agsl         optional
    settings.schema.json optional
~~~

Only src/main.js or src/main.ts, not both. Optional distribution root files are listed in [package format](packages.md). Other project files (e.g. .env, node_modules and source tooling) are not copied. Put only distributable assets into assets/. Do not include private keys, credentials or sensitive information. Never put secrets in package source or assets.

TypeScript uses the pinned official compiler (ES2020, strict, no DOM/Node declarations, no implicit package resolution, no imports/exports or reference directives). The SDK declarations are available in [types/edgez.d.ts](types/edgez.d.ts); in an editor, include them in your local tsconfig files list. Build ignores project-supplied tsconfig and cannot load arbitrary module graphs. No bundler or external dependencies at runtime. Combine code into one script yourself for v1. The TypeScript handler return type rejects asynchronous handlers; normal functions with no explicit return work. Plain JS build checks syntax, not capabilities or arbitrary runtime behavior. Do not treat static validation as a security sandbox.

## Developer refresh

~~~sh
python3 edgez.py dev my-plugin --out my-plugin-dev-02
~~~

Copy the distribution folder to an accessible location on your Android device, or import the ZIP. In Plugins → Add plugins select Single folder, or use Plugins → Installed plugins → Linked sources. Review manifest, SHA-256 and permissions. Enable the installed plugin and approve the exact package separately; the UI writes its configuration. For an already-active package, Try live update attempts the new generation and preserves the previous selected package if activation fails. Same-version edits require the folder path; normal ZIP updates must increment version. No background folder watcher or automatic ADB upload. The developer command creates a new importable folder without connecting to a device.

## Activation-local state

QuickJS v1 creates a fresh context for every handler. For transient state use
`request.state` and `edgez.state.put(key, value)` / `edgez.state.remove(key)`.
The host keeps it in memory only, scoped to the current activation, with 64 keys,
2,048 characters per value and 8 KiB total JSON encoding. It is not written to
storage, settings, diagnostics or package exports. The state snapshot reflects
the previous successful callback, not uncommitted operations in this callback.
All proposed changes are preflighted before any operation executes; revocation,
failure, unload, reload and runtime suspension clear the state. No additional
storage grant is needed. Persistent settings and state remain separate.
This prepares gesture/event-driven plugins; it does not expose a touch stream
or imply a tested per-frame latency.

## Experimental scoped input regions

`edgez.input.create(id, x, y, width, height)` declares a touch region in
screen basis points (0..10000); `edgez.input.dispose(id)` releases it.
Requires both `sdk.input.capture` (explicit interception permission) and
`sdk.overlay`. This is not global touch observation. A region must lie
against a display edge and be no more than 10% thick, maximum 48 regions
per activation and 25% summed display area. No focus, full-screen input,
lock-screen capture or multi-touch support in this slice. No input regions
during uncommitted update trials.

For a complete edge layout, `edgez.input.replace(regions)` validates up to
48 regions in a single operation before tearing down the old set. Only
non-input callbacks may replace the whole layout. All old gestures and
their continuous sessions/timers are invalidated; if a native attach fails,
the activation fails closed (not an atomic Android window transaction).
An empty array releases all regions. This avoids exceeding the 32-operation
callback quota when building 44 segmented edge/corner regions.

Each owner receives `kernel.input.touch` events directly for its regions
(no subscription), with args region, phase (begin/move/end/cancel),
gesture (host sequence ID), x/y (local pixels), rawX/rawY (display pixels),
uptimeMs. Cancellation uses gesture=0, zero coordinates/time; it invalidates
pending work for that region. Only volatile state edits are permitted from
cancel callbacks. Adjacent moves of the same gesture coalesce; overload
fails closed and releases input. Viewport events invalidate old windows;
dispose old region IDs before recreation. Idle viewport invalidations do not
enqueue redundant cancel callbacks. Revoke, lock, suspend and unload remove
regions, pending work and scoped resources. Script logic interprets samples.

The feature is experimentally implemented and JVM-fixture tested, not
physically verified. External package execution remains gated. Actual
Android touch delivery, latency, rotation, system gestures, recovery and
scope enforcement require authorized device verification. No existing gesture
bindings are migrated by this API alone.

## Continuous command sessions (experimental)

Within an owned input callback, use `edgez.commands.begin(handle,id,args)`,
`update(handle,"delta",signedChange)` or `update(handle,"fraction",0..1)`,
then `finish(handle)` or `cancel(handle)`. Four active sessions maximum.
A handle belongs to the exact owner/region/generation/gesture. Each operation
uses the existing command registry and capability broker; the target must
advertise continuous mode and the plugin must have its explicit command and
capability grants. Beginning outside a real owned input callback is denied;
no delegated or ambient continuous action. Delta per operation is bounded
to ±1000. The host synchronously cancels sessions on input cancellation,
region removal, permission/lock loss, runtime failure and unload, and cancels
unfinished handles after END. A script cannot keep a continuous action alive
without input. This is a conservative v1 input-driven slice, not all future
continuous action providers. Actual volume/brightness latency is unverified.

## Scoped one-shot timers

Declare and approve `sdk.timers`. `edgez.timers.set(id, delayMs)` replaces
a same-ID timer; `edgez.timers.cancel(id)` releases it. Delay 16–60000 ms,
16 simultaneous handles per activation, no repeating API. Firing delivers
`kernel.timer` with args.id and args.delayMs; it uses the usual fresh JS
context and volatile state. A timer from an owned input callback is bound
to that region generation, including after normal END for double-tap delay;
region invalidation or cancellation removes it. A timer scheduled from a
delegated command keeps the original caller authority and expiry (3 seconds);
it cannot elevate privileges. Uncommitted trials cannot schedule timers.
Cancellation also invalidates a queued or in-flight timer response. Runtime
suspension, revoke, unload and failure cancel all owned timers. The host
schedules only requested one-shots, not polling. Do not schedule background
work unnecessarily; physical timing and performance require measurement.

## Configuration validation (experimental)

An optional synchronous `validate(request)` handler must return exactly
`true` for an acceptable KDL configuration. The request has only candidate
`config`; args, storage, state and system are empty. All operations are
forbidden, including caught attempts to enqueue an operation. The host
independently rejects nonempty operation batches and closes the temporary
isolated worker. Missing validators, rejection, unavailable worker, timeout,
or stale package generation cannot authorize automatic live reload.
This check is not activation: successful validation alone cannot prove
that resource acquisition or subsequent activation will succeed. It does
not widen grants or bypass production admission.

## API and limitations

- [SDK ABI and examples](README.md), [TypeScript declarations](types/edgez.d.ts), [manifest schema](manifest.schema.json)
- [Package format, approvals and live update](packages.md)
- [System information reference](system-info.md), [restricted host command policy](policy.json)
- [Plain JS example](examples/hello.js) with [manifest](examples/manifest.json)
- [System monitor example](examples/system-monitor.js) with [manifest](examples/system-monitor.manifest.json)
- [Starter templates](templates/)

The CLI validates the portable package format and current restricted command policy. It cannot determine which dependencies are installed on your phone, permissions that you have granted, or whether Android hardware features are available. It does not execute plugin code, and JS syntax accepted by Node may still be unsupported in QuickJS. The Android validator and runtime remain authoritative. The host regression suite cross-checks generated valid/malformed fixtures and executes known examples on actual Android QuickJS; this does not prove that every arbitrary archive or script is compatible. Styling/shader assets are admitted but their rendering APIs are future gates. No direct file, network, Java or Android access.

Run SDK CLI tests with python3 -m unittest discover -s tests -v (compiler installed). The build tool itself is separate from the Android host. No signing or release publication is performed by this SDK.

### Experimental owner configuration snapshots

`request.config` is a read-only-by-contract array of KDL nodes (name, args, props, children), bound to the activation owner. The host supplies a preloaded immutable snapshot on activation; absent configuration is an empty array. No includes, grant declarations, source paths or writes cross the SDK. Bounded to 16 KiB encoded; aggregate wire quota still applies. The host now supplies reviewed per-plugin KDL snapshots; use the linked configuration editor for supported settings and the explicit validated reload path. Older hosts may not supply snapshots.

## Foreground plugin screen (experimental)
Use the presentation example and copy its manifest to your project as manifest.json and its JavaScript to src/main.js. Build and validate normally. When package execution has passed the device gate, approve the exact package including sdk.ui.presentation, activate it, and select Open plugin screen in Community packages. The screen does not open on activation, and no separate overlay permission is needed. Respond to host-only open/action events with one render or close operation; action IDs are scoped to the current screen revision. A stale response is discarded after dismissal. System navigation and host owner/close controls remain visible. No fullscreen input capture, display pixel processing, or Android device validation is implied.

## Experimental physical volume-key input
Request sdk.input.keys separately from sdk.input.capture. In activate(), claim one or both physical volume buttons using edgez.keys.capture; handle kernel.input.key in event(). Use volatile state and explicitly approved sdk.timers for recognition. Do not infer keyboard input or rely on key repeat delivery. An existing native binding wins until the native path is disabled by a reviewed migration; another SDK owner cannot take an already claimed key. A canceled key invalidates the activation instead of dispatching a late click. The experimental Gestures package keeps touch and button capture separately disabled by default; its reviewed migration export preserves existing physical-key bindings.

## Real-screen effects
The experimental Screen Shaders package in plugins/shaders offers KDL-configured reviewed recipe stacks through sdk.screen.effects. Start is an explicit user action in the package card or, on screenConsent-capable hosts, the plugin panel, followed by Android MediaProjection consent. No effect begins on activation. No pixels, raw Android objects, arbitrary shader code or consent token are available to scripts. Runtime checks grants, owner generation and capture-target recipe bounds; clearing the stack closes its registration and any session. Current host compatibility path also uses this renderer; actual Android delivery, feedback and performance must be checked on the target phone.

To add a finite ripple to the already-live source, configure water-ripples in the stack with progress defaulting to 1, then call edgez.screen.pulse("water-ripples","progress",0,{pointer:[x,y]},1200) in an explicit command. The host checks the existing plan and owner, animates natively and restores the offered stack. The Screen Shaders package exposes a typed ripple command; other packages require command/provider grants to invoke it. No-op if capture is inactive.

For an on-demand compact panel use the same presentation render callbacks. Declare sdk.ui.presentation, sdk.ui.panel and sdk.commands. The reserved open-panel command is registered by the host; do not register it in JavaScript. Bind it through an explicitly approved user-action surface or select Open floating panel. Cross-package calls require the declared dependency, exact command and capability; the user-action proof is not part of the wire API. Do not retry opening from background callbacks.

### Explicit bounded sessions (experimental)

The generic session API adds `sdk.ui.session` for modal surfaces and `sdk.audio.visualization` for output-mix spectrum surfaces, and sdk.audio.microphone for separate microphone input. See `types/edgez.d.ts` for the discriminated spec. `edgez.session.open(spec)` requires a fresh host-issued user intent (interactive command or presentation action); a presentation must close in the same response. No activation/ambient starts, trial execution, raw screen input or audio samples. The native host owns the modal deadline (1–14400 seconds; audio may use 0 for no deadline), emergency exit, rendering and lease teardown. Modal callbacks are `kernel.session.swipe` (zone, direction, uptimeMs) and `kernel.session.action` (action); only the latter may invoke one approved command. Use `edgez.session.close()` to end a session. Android retains system navigation, permission and lock surfaces. Output-mix audio may be unavailable on some devices.

Audio sessions render a reflected pair along both short edges (portrait top/bottom, landscape left/right). The audio spec uses position `short-edges`; legacy corner values remain accepted and use the same paired layout. Strip depth is 3–20% of the long axis, plus optional edge gap. Both use a single FFT stream and shared smoothing frame.

Audio spec accepts optional source, intensity, adaptive, minHz, maxHz, frequencyOrder, gapDp, roundedCorners and depthPercent. Microphone requires its distinct grant and explicit Android foreground service eligibility; no raw samples cross the SDK. No ambient or trial capture. A config reload closes the old capture lease.


Session toggles: a command or visible presentation can use request.sessionActive (owner-only host lease snapshot, absent on older hosts) to close an existing session or request a new one. Opening still requires a fresh interactive intent and all existing permissions; never infer running state from a saved JS flag. On older hosts expose explicit Start/Stop instead. Camera, microphone, screen capture and input-locking sessions must not silently start on boot.

Managed audio declarations: `edgez.session.configureAudio(spec, autoStart)` is activation-only, inert during staging and trial; only indefinite audio accepted. Host starts playback after activation/commit when sdk.audio.autostart and source grants are approved. Initial microphone capture always requires explicit interactive start. Host snapshots actual lease state and source at exact-receipt config transaction boundaries, reopens previously running same-source sessions after commit, preserves stopped state across ordinary edits, and restores prior state on rollback. `edgez.session.toggleAudio()` is command-only and uses actual lease state, requires valid caller and appropriate source grant for start. No raw samples or arbitrary new capabilities. External Android automation is a host-owned, optional, digest-bound playback-toggle token, not a general script IPC interface.


Settings schema v2 additionally supports optional choice optionLabels (map of existing stored IDs to readable text) and visibleWhen {key,atLeast} against a nonconditional numeric scalar. Both are inert metadata; no new authority. First scalar edit on a missing local file creates a default-based KDL document via the same digest/revision-bound validated transaction after explicit local folder write approval. The modal session layout may be "grid" (default, up to 8 actions) or "dial" (up to 12). The rotary selector scrolls a passive list, a separate stationary center tap activates only the selected ID, and center hold/Back remains an independent emergency exit. No raw rotation or touch data crosses the SDK.

Audio source "both" requires both playback and microphone grants, each tied to session cleanup. Optional twoColors and micColor separate the two independently normalized series; false combines by per-band maximum. No implicit microphone start.

Settings section metadata editor:"swipe" selects a generic native 3x3 swipe editor for a two-choice sheet with exact nine zone and four direction options. Pair/preset changes validate and commit atomically against the installed schema and source revision; no grants are changed. The dial layout has actual angular rotation, a haptic selection detent, two-row animated list, and a center click; no in-modal emergency shortcut. System lifecycle and revocation always close the window.

### Real source sessions
A package can request a bounded `session.open({kind:"camera", ...})` with `sdk.camera.preview`, using a separately approved Android Camera permission and a visible foreground start. The optional `save:true` additionally requires `sdk.camera.save`; only a stationary user tap on the camera preview can save the current filtered square JPEG to DCIM/EdgeZ. JavaScript cannot request a save, read the photo, or obtain camera frames. The native source stops on revoke, lock, source loss or rotation.

`kind:"frozen-screen"` requires `sdk.screen.inspect`, Android 14+ and separately enabled WindowSnapshotService. It captures one real display image in RAM after a fresh user action and provides a bounded native laser/pinch/pan/rotation viewer. It cannot stream, persist or export screenshot pixels to JS. No bypass of Android protected content. Use explicit gesture/Spotlight invocation from the target app.

Catalog events include `fields` in each approved command row as a compact map from field name to `[type,required]`. A single reviewed invocation from a presentation action accompanied by close is dispatched after the old presentation retires; other input or ambient callbacks do not acquire this handoff. The broker still validates exact grants, argument types, availability, generation and nested caller authority.

## Shell primitives
The engine exposes role-scoped HOME presentation, bounded alphabet-prefix app catalog pages, card/list/tile presentation layouts, action hold IDs, percent slider input, and optional panel placement. Only the HOME Activity renders the alphabet rail. The plugin chooses labels, grouping, layout and actions; it does not receive Android Views.
Notification catalog access is explicit, unlocked, separately consented and requires sdk.system.notifications. It exposes bounded current-page records and expiring opaque tokens, not raw PendingIntents. Opening/dismissing requires a fresh user action and exact command approval. No background notification subscription or history.
Status HUDs may request compact rendering, preserving the owner label. System controls are public best-effort readings; absent permission/unsupported data is not fabricated. Version-2 settings schemas support 128 fields in bounded sections. Optional command provider namespaces are bounded to 16; every command remains exact and reviewed.

A presentation may respond to a user action/input with one approved invocation and `presentation.refresh()`. Host emits a single read-only `kernel.presentation.refresh` callback with result completed/requested/unavailable/failed/refreshed and fresh system readings. No action may be invoked from that callback. Tile action state (on/off/unknown/action/unavailable) and icon hints are presentation metadata only. The optional approvedOptionalCommands request list is exact receipt metadata for default bindings, not authority to execute; the broker still checks current permission and availability.

Settings schema v3 adds bounded `bindingTemplates` metadata for the generic keyed-child draft editor. Each template declares an ID, label, parent and child KDL node names, labels for their keys, and 1–64 labeled choices for each key. The host offers those inert choices when adding a simple no-argument action binding; it does not infer a grant, start capture, or bypass the existing package configuration validator. Existing v1/v2 schemas remain supported; v3 packages need a host that understands v3.

A v3 binding template may optionally declare `argumentNode`, a safe KDL node name for literal typed arguments. The editor supports up to 16 schema-described text, boolean, integer or finite number values for a new binding. This is inert metadata: registered command schemas, package validation and current approvals remain authoritative. Existing rich bindings are not rewritten.

Modal sessions may specify accessSec (0–1800). Approved non-in-place actions temporarily replace the modal with a movable countdown return surface. The original session deadline continues; failure returns immediately, expiry restores the modal unless the main timer ended. The host retains lock/revoke cleanup. Scalar action settings accept a command ID and optional bounded JSON arguments; declarations and exact grants still apply.

### Placement settings editor

A settings section may declare `"editor": "placement"` on a leaf page
containing 1–12 unconditional choice fields. Each choice has exactly
`off`, `auto`, `left`, `right` as stored options. The host renders a
configured-label placement preview and direct choices; actual readings,
automatic placement, overflow and real pixel positions remain plugin-owned.
No capture, data acquisition or grants are added. Invalid values are not
coerced; all changes use the same digest/revision-bound KDL transaction.
Older hosts that do not recognize this editor reject the new package schema;
retain the previous compatible package and update the engine before using it.

### Toggle-grid settings editor

A leaf settings section can declare `"editor":"toggle-grid"` when every row is an unconditional boolean toggle. Existing sheet/page limits (6/12 rows) apply. The host renders configured visibility, not actual device state; selection uses the ordinary package digest/source-revision-bound scalar transaction. Invalid values are read-only. The grid cannot declare arbitrary actions, permission requests or child sections. Older engines reject unknown editor metadata, so update the engine before installing the new package.
