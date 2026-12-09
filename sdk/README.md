# EdgeZ SDK v1 — implementation contract

[![SDK license: MIT](https://img.shields.io/badge/SDK%20license-MIT-blue)](LICENSE)

The SDK is open source under MIT. This license does not apply to the closed-source Android engine or its APK.

**Start here:** [Build a plugin with a coding agent](agents.md) · [Android access, permissions, actions and dependencies](android-access.md) · [Plugin interfaces](interfaces.md) · [CSS snippets and appearance](appearance.md) · [Publishing and proposing plugins](publishing.md).

The host is a local-first Android kernel; plugins are optional, scoped extensions. Start with [developer quickstart](developing.md), [types](types/edgez.d.ts), and [manifest schema](manifest.schema.json). This reference describes SDK ABI v1 as shipped with EdgeZ 0.1.16; see [distribution status](NOTICE.md). Examples are not automatically activated. [Publishing](publishing.md) describes the existing GitHub import path. The historical P-numbered notes below document successive SDK slices; later additions supersede earlier limitations. See the current feature flags and types, and distinguish implemented primitives from physical device acceptance.

A single JS source calls edgez.define with synchronous activate/command/event handlers. Each callback uses a fresh QuickJS context; no module loader, require, fetch, OS or Java APIs. Request has phase, name, args, approved storage snapshot. The host checks a bounded batch of typed operations. Register commands and subscribe only during activate. All commands are namespaced to the admitted plugin ID; no other owner's registration. Explicit grants required for effects; command results acknowledge dispatch, not completed external action. Event handlers may perform only their approved autonomous actions; invoked command effects retain original caller authority. Errors/timeout discard the runtime and clean its resources.

Permissions: sdk.runtime, sdk.commands, sdk.events.viewport, sdk.storage, sdk.overlay, sdk.graphics; target command capabilities and explicit IDs additionally required. Storage is private owner-specific strings, max 128 keys/32 KiB; overlay v1 labelled, touch-through HUD (up to 4, max 25% area each), no native View access. HUD text may include up to 16 U+FFFC placeholders with an ordered `icons` array of fixed host-drawn names: wifi, cellular, vpn, battery, charging, silent, vibrate, ethernet, bluetooth. The count must match exactly; unknown names are rejected and accessible descriptions identify the icons. Supply `icons` on both create and update. This requires the updated host; check `edgez.features?.inlineOverlayIcons === true` and provide plain text on older hosts. `edgez.features?.catalogChain`, `edgez.features?.presentationBefore`, and `edgez.features?.presentationGroups` similarly signal bounded catalog chaining, previous-list callbacks, and list group headings. Flags do not grant capabilities or commands. No background polling. Lock/revoke/disable closes resources. SDK command and event payloads are scalar fields; use JS safe integers. No promises/timers/asynchronous handlers; use approved events and storage. A failed operation batch may have already dispatched earlier OS actions, so avoid treating it as a transaction.

See [fixture](examples/hello.js) and [package format](packages.md).

P31b: [System information reference](system-info.md) and [monitor example](examples/system-monitor.js); each topic explicitly granted, no ambient private data or idle listeners.

P32a: [package format and local installation](packages.md), [manifest example](examples/manifest.json). Packages are installed inactive; P32b1 adds separate digest-bound approval and KDL activation, dependency readiness and command dispatch. P32b2 adds [live developer refresh and failed-activation rollback](packages.md) with separate review and bounded trial.

P33: [CLI quickstart and tooling](developing.md), [manifest schema](manifest.schema.json), [restricted host policy](policy.json). Host CI is configured to cross-check CLI and Android validation. This public preview provides the CLI and developer documentation.

P34: [offline previews and bundled index](previews.md); optional inert README, bitmap and declarative simulation, no plugin execution. Public catalog publication remains pending.

### Canvas (P40c)
Use edgez.canvas.create/update/dispose for bounded labelled touch-through native drawing. Requires both sdk.graphics and sdk.overlay; shares the four-surface/25%-area per-surface limit with text HUDs. Up to 64 normalized rect/circle/line marks per scene, #AARRGGBB colors, no images, text or raw Canvas/Android handles. Updates are event-driven; no background drawing timer. Lock, revoke, disable and unload close owner surfaces. Physical isolation validation remains mandatory before enabling unverified external execution.

API33+: edgez.canvas.effects(id, [{id, uniforms}]) applies an ordered stack of up to five original built-in recipes to that owner’s opaque Canvas content. Every uniform is a numeric vector (scalar = one-element array); omitted values use defaults. Stack cost is bounded to 128 estimated nested samples. edgez.canvas.animate(id, effect, uniform, to, durationMs) interpolates one scalar natively, at most 30 fps for 1–60000 ms, stopping on hide/unload. No new frame callbacks or arbitrary source passed to worker. Unsupported effects fail closed. See examples/shader-canvas.js (original 11 recipe IDs, command-bound animation) and examples/ambient-shader.js (explicit light-sensor subscription). These source examples are included in this SDK and are not automatically activated. Actual GPU and isolated production service testing remain pending. See also plugins/glowing for an opt-in demo using the own-surface-only glowing recipe.

### Foreground app observation

With an explicitly approved `sdk.system.foreground` capability, a plugin may subscribe to `kernel.system.foreground`. The callback receives the current best-effort `r.system.foreground` reading, including a package and label when a stable launchable foreground app is available. This is shared regardless of whether an app was opened by Spotlight, a gesture, or Android itself. A launch command being accepted is only a request; it does not prove that the app opened. Readings can be unavailable, coalesced, or omit non-launchable and protected surfaces, and do not enumerate open tasks or prove that an app closed. Access ends on revocation, lock, or teardown.

Presentation catalog app searches accept `options.offset` from 0 to 2048, including ordinary queries. `r.system.apps` reports `offset`, `count`, and the returned records. Advance by `records.length`, because the bounded wire response may truncate a page. An empty page must stop pagination. A changed query starts at offset zero; this is a live catalog, so installed-app changes between pages may shift results. App access is rechecked after the asynchronous read, including revocation and presentation closure.

Optional `options.limit` (1..32) caps each requested app and command page independently. Omit it for the original page sizes. It is not accepted for notification-only searches; byte limits may still make a page shorter than requested.

With command discovery enabled, `options.checks` may contain 1–16 distinct command IDs. The callback's JSON `args.commandsAvailable` contains only requested IDs that are currently approved, available and discoverable, irrespective of the selected page. JSON `args.commandsGroups` maps checked available IDs to their groups, subject to a 4096-byte bound; `args.commandsGroupsOmitted` reports groups that did not fit. These are point-in-time display hints, not invocation grants; authorization and availability are checked again on execution. A command catalog request requires the discovery capability.

Command discovery is independently paged with `options.commandOffset` (0..256). The catalog callback has JSON `args.commands` and numeric `args.commandsNext`, `args.commandsTotal`, and `args.commandsOmitted`; advance using `commandsNext` until it reaches `commandsTotal`. A nonzero omission means a descriptor was too large for the bounded wire response and was skipped. Results are ordered by query relevance and stable label/ID tie-breaks. The list is rediscovered and filtered against current approvals and availability for each page, so changes between pages can shift entries; invocation always rechecks authority. An offset does not grant access to undeclared or unapproved actions. A catalog callback may request another catalog page, up to five catalog callbacks in one presentation interaction; exceeding that bound fails the callback. Every page is rediscovered and the continuation carries no command-selection authority.

List presentations may set the optional `render` arguments `more` and `before` to opt into revision-bound `kernel.presentation.more` and `kernel.presentation.before` continuations. These callbacks carry no command-selection authority and may only render, close, search the catalog, or update volatile state. Android list views request continuation at the appropriate scroll boundary and offer Load more and Previous results controls for short lists and accessibility. Live input edits must settle before continuation; stale and busy revisions cannot request it. When `edgez.features?.presentationGroups === true`, list actions may include a plain-text `group` (at most 80 characters); consecutive actions in the same group receive an accessible heading. Older hosts should receive `detail` instead of `group`. The plugin owns group ordering.

### On-demand foreground presentation
An explicitly approved `sdk.ui.presentation` grant permits a user-opened screen inside the EdgeZ Activity. The host supplies `kernel.presentation.open` and revision-bound `kernel.presentation.action` events. Use `edgez.presentation.render(title, body, marks, actions)` or `edgez.presentation.close()` exactly once per presentation callback. Up to 64 normalized canvas marks and eight uniquely identified buttons; plain text only, no raw Views or screen pixels. The host supplies owner identity, close and Back; lock, revocation, unload and leaving the Activity tear down the screen. No background opening or arbitrary event subscription. See [example](examples/presentation.js) and [manifest](examples/presentation.manifest.json). This is an owned foreground UI, not cross-app fullscreen processing, and production package activation remains gated on actual Android isolation validation.

### Physical volume-key capture (experimental)
An explicit sdk.input.keys grant permits only VOLUME_UP and VOLUME_DOWN, unlocked and interactive. Call edgez.keys.capture(["VOLUME_UP"]) once during activation, never from a command/event or pending update trial. The host claims the requested set exclusively (existing native capture takes priority during migration), emits kernel.input.key with key, phase (down/up), and monotonic uptimeMs, and consumes matching repeat/up without sending repeats. A plugin cannot select arbitrary key codes, observe keyboard text, or send fabricated input events. Cancellation, lock, revocation, unload and safe mode invalidate pending callbacks and timers; a matching release never reaches a replacement owner. This is deliberate interception, not passive key observation. Android device delivery remains unverified and external package activation is still gated.

### Real-screen effect plans (experimental)
Request sdk.screen.effects to offer a bounded ordered stack with edgez.screen.effects([{id:"grayscale",uniforms:{strength:[1]}}]). This targets CAPTURE, not an owned canvas. Only reviewed built-in recipes and validated numeric uniforms; empty stack revokes the offer and ends its owner session. An active approved package can offer a plan; no direct capture start, source tokens, pixels or screen readback are exposed. Supporting hosts allow an explicit panel selection to request the trusted Android consent flow (screenConsent); fresh Android consent is required each session. See plugins/shaders for the host repository example; physical isolation and screen rendering remain pending. A real-screen offer is not an active capture.

The optional command-only edgez.screen.pulse(effect,uniform,from,fixed,duration) temporarily interpolates a validated scalar to its offered value on an already active capture session; 16..5000ms, one pulse per batch, fixed uniforms restored at completion. No active source means no-op; no capture start, pixel access or ambient input.

### On-demand compact panel
With the additional explicitly approved **sdk.ui.panel** capability and sdk.commands, the host registers the reserved namespaced command <owner>.open-panel. It uses the same presentation callbacks and revision checks as the foreground Activity, but a bounded host-rendered focusable overlay. The command accepts no arguments and requires a host-held, expiring, one-use user-action proof: an ambient event, activation, or timer cannot mint one. A delayed input callback may retain only the original proof. The caller must have the exact target and sdk.ui.panel capability as well. Direct Open floating panel in package details is also an explicit host action. Back, Escape, Close, outside touch, lost input, lock, revocation and teardown close the lease. There is no raw keyboard access, background opening, arbitrary HTML, or full-screen capture. Android keyboard/inset behavior still requires device acceptance.

**Tactile feedback:** sdk.feedback.haptic and edgez.feedback.pulse() request one fixed 18 ms pulse, from a current owner input/key/explicit presentation action or its bounded delayed callback only. One-use proof, shared 80 ms rate limit, no activation, ambient or background events. Missing grant is a no-op; no duration or repeat controls are exposed. Native compatibility keeps its original haptic setting, external scripts own theirs.

**One-shot path capture:** sdk.input.path with sdk.commands permits edgez.path.enable(maximum = 1) during activation, which registers the host-owned <owner>.arm-path command only when requested. Explicit user action and exact target/grant are required; activation and ambient callbacks cannot arm capture. The host owns the visible cancel window, a five-second timeout and 1–4 strokes (up to 128 normalized points total, 1–5 fingers settled before movement). Multi-stroke capture finishes after the requested maximum or 450 ms of idle time after release. The overlay is closed before the host emits kernel.input.path. Arguments are width/height in pixels, density, physical rotation, fingers and points (JSON string of [x,y,elapsedMs] where x/y are basis points), plus strokes (JSON array of objects with fingers, modifiers and points; time is relative to the first stroke). The legacy fingers/points fields describe the first stroke. The callback may invoke approved discrete commands, update volatile state or request bounded tactile feedback. No rearming from captured-path callbacks, arbitrary input stream or screen pixels. Device acceptance remains separate.


## Declared physical keyboard shortcuts
The optional sdk.input.keyboard capability exposes edgez.shortcuts.capture(claims) during activation. Each claim has id, path (1–4 canonical chords with key and modifier mask: Shift=1, Ctrl=2, Alt=4, Super=8), context (global or app:package), exact command ID and typed args. At most 64 claims per activation; Ctrl/Alt/Super required for text-producing keys. F1–F12 and the bounded media/display/function vocabulary can be unmodified. Android external hardware keyboard only, unlocked and interactive; ordinary typing is neither captured nor passed to JS. Native compatibility capture takes precedence. The host synchronously reserves only currently available authorized claims, filters context, and emits kernel.input.shortcut with opaque stream index, step, phase, matching claim IDs (JSON string) and monotonic uptimeMs. JS decides actions, sequence timing, hold and repeat. No raw key stream, hardware ID or foreground name. First-chord conflicts are exclusive; lock, context changes, modifier interruption, revoke and teardown cancel pending deliveries and timers. Physical device delivery and latency are still unverified.


### Composed edge input
Region declarations accept optional maxPointers (1 by default, maximum 5). Values above 1 require the distinct sdk.input.multitouch approval alongside sdk.input.capture and sdk.overlay. The host samples only the owner region's pointer centroid, cancels after count changes mid-motion, and emits END only after every finger is released within the bounded release window. Events add fingers, a pointers phase, and modifiers (Shift=1, Ctrl=2, Alt=4, Super=8) sampled from those owned touch events, never an ambient keyboard stream. The buttons field is an initial held mask of the same package's exclusive sdk.input.keys lease (volume up=1, down=2); release or revocation invalidates modified deliveries and delayed callbacks. This is not a global key-state API. Lock-screen SDK input remains denied. Physical Android delivery, latency, and keyboard modifier behavior require device acceptance.

Request.storageWritable is an advisory boolean for the current callback, including inherited authority and staging restrictions. The host still checks every storage operation; validation receives false. A script may keep RAM state when storage is unavailable. Foreground readings may include launchable and label; these are best-effort public app metadata, not task IDs or running-process state.

### Optional visual launch transitions
The existing android.launch command accepts optional transition (gradient,
slide, crossfade, zoom, none), direction (left/right/top/bottom), and durationMs
(integer 0..800, default 220). Without transition, direction/duration are not
accepted. Ordinary launch authorization is unchanged. For a visual effect,
every delegating caller must hold sdk.ui.transitions and the broker must have a
fresh one-use user-action proof; a separate explicit OS-enabled, owner-bound
snapshot session must also exist. Missing authority or images means normal
launch, not a capture grant. The renderer never exposes pixels or a screen
acquisition API to JS. Request.elapsedMs is an advisory monotonic host-instance
time, zero for pure validation, not a wall-clock timestamp.

### Optional action providers
An optionalCommandProviders array declares plugin namespaces whose exact command IDs appear in commands but are not mandatory lifecycle dependencies. It cannot overlap dependencies or self, and must be used. The digest receipt still approves exact commands and capabilities; discovery lists the live authorized descriptors. A granted optional command whose provider is unavailable is a no-op, not a worker failure; malformed arguments and denied registered calls remain rejected. No implicit grant, provider startup, or unbounded command authority. Older hosts reject this field; use a compatibility manifest for those hosts. Host KDL editing exposes the engine action list, including argument schema and approval status.

### Plugin-owned settings layout (schema version 2)
See [plugin interfaces](interfaces.md) and the [schema examples](tests/fixtures/quick-settings.schema.json).
Declare sections with stable IDs, labels, descriptions, presentation
("sheet" or "page"), owned scalar keys, optional parent page and optional
per-field visibleWhen {key, equals}. Every setting key belongs to exactly
one section. Only a nonconditional toggle or choice can be a visibility
prerequisite. Layout metadata is inert and digest-bound; no raw code, grant,
path or arbitrary Android UI. Both CLI and Android reject invalid graphs.
Version 1 still receives generated sections. Typed edits share the exact
digest/revision-bound KDL transaction with search and package settings.

Compact status HUD styling is advertised by compactHudStyle: optional final create argument {textSp:8..24, rows:1..4, align:left|right, gradient:0..30}. The reviewed Status Bar provider uses a fixed-row label-free renderer; attribution remains in window/accessibility metadata. Package manifests/receipts may declare up to 48 capabilities; all remain individually approved. Choice metadata may specify legacyBoolean with false and true mapped to two declared options; old booleans are read without rewriting until an explicit edit.

### URI and Automate integration
See [uri.md](uri.md) for the actual outbound commands, named Automate bridge, Obsidian provider, and scoped inbound receivers. No general edgez:// endpoint exists in the current host.

### HOME viewport and alphabet rails
For the approved HOME presentation only, the host may include an integer `args.homeCapacity` (4–12) in `kernel.presentation.open`, estimating visible rows from the viewport and saved pinch scale. Providers retain pagination policy and should use their configured capacity on older hosts. The optional `alphabetVisual` input field controls visible rails independently of `alphabet` touch sides; hidden rails reveal while sliding. Check `edgez.features.alphabetVisual` before using the field.

### Visible notification catalog updates
If `edgez.features.liveNotificationCatalog` is true, a notification-only catalog request may set `live:true`. The host coalesces listener invalidations and reruns the same revision-scoped catalog while its presentation remains visible and authorized. No polling, raw listener callback, ambient text, or interactive authority is granted; close, revoke, lock and unload remove the observer. The notification catalog additionally exposes an `ongoing` boolean on supporting hosts.

### Inline tile sliders
On hosts advertising `edgez.features.inlineSliders`, up to four tile actions may set integer `slider:0..100` without card, hold or appPackage metadata. The host renders full-width level controls and sends a revision-bound `kernel.presentation.input` with that action ID and decimal percentage on release. No continuous command authority is granted. Unavailable sliders and forged IDs/ranges are rejected; read real state on refresh. Older hosts retain the separate slider input screen.

### Fullscreen cards and compact action rails
Hosts advertising `fullscreenCards` accept `placement:"fullscreen"` for card layouts without an input, and optional black/dim/charcoal card background. Cards can have a display-only `appPackage` icon and a unique `dismiss` action ID. Swipe dismissal dispatches that reviewed action on the current revision; it does not grant Android task control, screenshot access or a new command. Older hosts use center/bottom/top card layouts.

Hosts advertising `compactListActions` accept at most eight leading list actions with `compact:true`, without card, slider, hold, dismiss, group or detail fields. The host renders them as a horizontally scrollable icon-and-label rail; ordinary rows follow. The rail cannot be used with alphabet input. The existing revision-bound selection contract applies, including keyboard navigation. Display-only app icons are best effort; missing icons fall back to a glyph.

### Recent apps and presentation-scoped shortcut discovery
With `recentAppAlphabet`, a prefix app catalog may specify integer `recentDays:0..30`. A positive value appends qualifying launchable packages to the end of the # alphabet group; date metadata remains native, and counts and pages refer to the same reordered index. Unknown/future install dates do not move. Normal app search is unaffected. Host label overrides participate in app search and alphabet grouping; renamed rows may carry an optional originalLabel.

Shortcut search can reuse a native presentation-scoped in-memory index of at most 512 public launcher shortcuts for five seconds. Larger catalogs are queried without retaining an index. Host and Android permission checks remain required on every query. Changing catalog source, closing, revocation, lock and unload retire the index. No persistent shortcut history, ambient shortcut read, additional permission or script API is introduced.

### Runtime performance
The trusted package settings page can display the last 128 bounded timing samples per phase (queue, catalog, worker, apply and total processing), median/p95/max and completion/failure counters for the exact active package digest. On-demand local diagnostics only: no payloads, query text, content, identifiers, network export, CPU-energy estimate or automatic polling.


### Declarative repeated configuration rows (settings schema v4)
A schema may add `repeatTemplates` with 1–4 named groups, each bounded to 64 rows, 1–8 variants and 1–4 typed positional fields. Variant names must be non-reserved, disjoint from scalar and binding nodes; name/arity selects the shape. Text, integer, toggle and choice fields are inert UI descriptions. Choice lists are capped at 128 and long lists have bounded searchable display. The editor preserves unsupported nodes and comments, requires the current source revision and exact package digest, and submits the whole draft to existing native/JS validation. Disabling preserves the original node with KDL slashdash. No new grants or command authority follow from this schema. Unsupported child-node configurations remain in the source editor; schema v6 adds a separate reviewed rich-action editor.

### Ordered repeated rows and rich actions (schema v5/v6)
Schema v5 permits an optional ordering object on a repeated template, naming
the visibility prefix and bounded custom-node sources. The two position
variants are a built-in choice and a custom text key with integer positions.
The trusted editor reorders visible rows without editing their actions or
hidden positions, preserving comments and validating the complete draft.
Schema v6 additionally permits 1–4 rootActionTemplates describing keyed action
nodes, argument children, secondary action and its argument children, with
bounded keys, labels and rows. The editor uses registered declared discrete
command descriptors and typed arguments, preserving replaced nodes with KDL
slashdash. Unsupported shapes stay in source. Both editors require an exact
package digest and source revision and existing native/JS validation; neither
changes grants. Older hosts need a compatible schema.

### Scoped document catalog
On hosts advertising documentCatalog, a presentation can search one local
Markdown folder explicitly selected in trusted settings and approved for its
exact digest with sdk.documents.search. Catalog options documents:true and
documentText:true select title/path or body matching, respectively (body
queries require at least three characters). Only relative paths, labels and
rank/match metadata are returned; no URI, note contents or persistent corpus
is exposed. Directory traversal and results are bounded. The index contains
at most 512 notes and uses a five-second metadata reuse TTL. A body batch reads
at most 128 files, 32 KiB per file and 1 MiB total, with an approximately
1.7-second cooperative deadline (provider I/O can take longer).
With documentPages, documentPage:"next" or "previous" is accepted only from
the corresponding revision-bound presentation event. Previous results retain
their page boundaries; later body matches append in ranked batches. The
session expires for navigation after 30 seconds idle and is retired on close,
source change, revoke, lock or unload. Partial means the scanned corpus is
bounded or unfinished, not a proof of absence. Coverage values report indexed,
namesChecked, indexIncomplete, bodyCandidates, bodyConsidered, bodyAttempted,
bodyLimited and bodyUnreadable. They are counts for this scoped scan, not
a census of the entire vault. New pages leave a small wire-size reserve
so later counter growth cannot alter previously shown page boundaries.
No background scan.

### Search provider protocol
With providerSearchEntries, the optional fourth argument of
edgez.commands.register(name,label,fields,searchEntries) publishes bounded,
typed named actions when sdk.commands.search-publish is approved. A consumer
needs discovery and the exact command grant. A providerResults catalog merges
these entries; the returned key and revision must be passed to
edgez.commands.invokePublished during a selected action followed by a
presentation close. The host revalidates the live provider, grant, key,
revision and exact arguments. No result can confer command authority.

With queryProviders, the optional fifth register argument true enables a
read-only search handler for that command. The consumer additionally needs
sdk.commands.search-query and the actual input must be
"provider plugin-namespace.command query". The dynamicProvider catalog option
names the exact command and the catalog query must equal that input suffix.
The provider receives only its own config and args.query in a disposable
worker; edgez.search.results emits at most 16 validated entries, no storage,
state, command or other side effects. Evaluation has a 1.5-second host
timeout. Results have an ephemeral selection ticket tied to the consumer
session, provider revision, and exact emitted arguments. They are invalidated
on new query, close, revocation or provider replacement. Ordinary searches
are not forwarded to arbitrary plugins. With providerDirectory, an explicit
command-only, lean catalog can list up to eight approved dynamic providers
filtered by metadata. This directory never runs a callback; choosing a
provider in Spotlight prefills the explicit query prefix. No automatic multi-provider fanout
or cloud/semantic index is provided.

### Optional card triple dismissal
With cardTripleDismiss, a card with an explicit dismiss ID may set
tripleDismiss:true. Three touch taps within the 350 ms decision window dispatch
dismiss; otherwise one or two taps focus the card. Drag, hold, card change,
revision change and detach cancel pending taps. Disabled by default in Niri;
keyboard/accessibility selection remains direct. This is virtual membership,
not Android task removal.

### Immediate live panel seed
A host advertising panelSeed accepts presentation.seed(title,id,label,maxLength)
during activation only. It declares an empty, centered live text editor, with
no actions, marks, stored query or selection authority. Only an explicitly
opened panel with current runtime, presentation and panel grants uses it.
The host publishes this busy revision-zero shell before running the open
callback; the seeded panel's open request has no ambient system snapshots.
The regular open callback should request its catalog and render the settled
results with the same input ID, live flag and maximum length. The native
editor keeps typed drafts and focus across that transition. No query or
action is dispatched against the busy seed. Worker failure, revocation,
lock and close still retire the presentation. Other hosts and non-panel
destinations retain their ordinary opening path.

### Home opening and foreground recents
On hosts advertising homeRecents, a fresh HOME open with a host capacity
hint receives system["home-recents"], a bounded list of launchable apps
observed in the foreground while a reviewed HOME provider is active.
No UsageStats permission, persistent foreground history or Android task
identity is provided. Metadata resolution and app icons run off the UI
thread. History is session-local and cleared on lock or loss of the HOME
provider. The HOME-open callback has no ambient app catalog scan; the
provider requests its catalog explicitly. Alphabet Home's default first
view is favorites and recent apps, including when returning from another
app. Explicit alphabet mode remains available. A rail selection initially
renders its own group only; continuation after scrolling can cross group
boundaries. Short lists use the saved vertical position.

### Recent installation-only catalog
With recentInstallCatalog, a presentation can request an apps-only lean
prefix catalog using query "#", recentOnly:true, recentDays:1..30 and
limit:1..12. Optional excludePackages contains at most 64 validated package
IDs. The existing app-discovery grant and presentation lease are required.
No mixed catalogs, alphabetWindow, contacts, notifications or command query.
Rows are ordered by first installation time descending; only app metadata is
returned, not install timestamps or usage history. Unknown/future install
dates are omitted. Offset paging and existing grant rechecks apply.

### Panel export opt-out
A manifest may set exportPanel:false to suppress automatic registration of
its host open-panel command. The default is true for compatibility. This
flag grants no capability, and does not change the separate user-initiated
panel permission or trusted settings preview. A consumer such as Home can
therefore request reviewed panel targets without adding a provider panel
command of its own. The manifest field is strictly Boolean.

### Additional negotiated presentation features

- `screenConsent`: `screen.requestConsent("window" | "display")` is accepted
  only with an explicit current presentation selection, nonempty offered plan,
  screen authority and terminal close. Host consumes selection proof, retires
  the panel and opens the trusted Android consent flow. No grant/token/pixels
  return to JS. Ambient or catalog requests cannot start capture.
- `filteredNotifications`: notification-only lean catalog accepts bounded
  include/exclude rules (optional exact package). The host filters at most
  2048 active entries before pagination, returns match count and completeness,
  and keeps notification authority only for the current presentation.
- `presentationWheel`: layout "wheel", 1–8 choices, optional action
  `preview` (reviewed own-surface recipe IDs and numeric uniforms only).
  Static generated sample, no capture or animation clock. Preview selection
  is local; Apply submits exactly one current revision action. Native wheel
  and list alternative are generic host UI. No input, card, hold, dismiss,
  slider, compact or additional canvas marks in this layout.

- `documentRoots`: negotiated explicit foreground document catalog option
  with query `vaults`, limit 1–8, no app/private-source mixing, text scan or
  continuation. Lists the current authorized roots only, without traversing
  files or exposing URIs/OS grants. Subject to the same presentation and
  document-link authority as ordinary document results.

- [Plugin learning metadata](learning.md) — optional, inert, author-provided lessons.
