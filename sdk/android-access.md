# Android access, permissions, commands and dependencies

This guide describes the existing SDK ABI v1. It is not an Android SDK
wrapper: a plugin is a single synchronous JS/TS script, executed in an
isolated QuickJS context. It has no Android Context, Java/Kotlin reflection,
JNI, unrestricted filesystem, network, shell or arbitrary Android API
access. All requests cross the engine's typed, bounded API.

## 1. Choose the appropriate API

| Need | Use | Declare |
| --- | --- | --- |
| Battery level, voltage | request.system.power | sdk.system.power |
| Clock/timezone | request.system.time | sdk.system.time |
| Display reading | request.system.display | sdk.system.display |
| Audio volume reading | request.system.audio | sdk.system.audio |
| Change media volume | edgez.commands.invoke("audio.set-volume", args) | command.audio + exact command |
| Launch an app | edgez.commands.invoke("android.launch", args) | command.android + exact command |
| Hardware brightness and veil | edgez.display.output(...) | sdk.display.output + Android Modify system settings |
| Show a panel | edgez.presentation.render(...) | sdk.ui.presentation; sdk.ui.panel + sdk.commands for floating panels |
| Persist own small state | edgez.storage.put(...) | sdk.storage |
| Scoped viewport changes | edgez.events.subscribe("kernel.viewport") | sdk.events.viewport |

Always include sdk.runtime. To register your own commands, declare
sdk.commands. For the complete permitted host command/capability names
see [policy.json](policy.json); for typed SDK methods use
[types/edgez.d.ts](types/edgez.d.ts) and [system-info.md](system-info.md).
The policy lists names, not all argument schemas or availability guarantees.

## 2. Declare permission requests in manifest.json

For a project created with the SDK, keep the generated identity and
metadata and edit the capabilities, commands and dependencies fields.
For example, a small media-volume panel:

```json
{
  "id": "plugin-volume-demo",
  "name": "Volume demo",
  "version": "1.0.0",
  "minSdk": 1,
  "maxSdk": 1,
  "entry": "main.js",
  "author": "Local developer",
  "description": "Set media volume on explicit user action.",
  "license": "UNLICENSED",
  "capabilities": [
    "sdk.runtime",
    "sdk.commands",
    "sdk.ui.presentation",
    "sdk.ui.panel",
    "sdk.system.audio",
    "command.audio"
  ],
  "commands": ["audio.set-volume"],
  "dependencies": {}
}
```

minSdk/maxSdk refer to **EdgeZ SDK ABI versions**, not Android API levels.
The current ABI is 1. Request only the capabilities actually used. The
commands array contains exact target IDs you intend to invoke; it is not
a declaration of commands your own script exports. Register your exports
in activate(), not by adding them to commands.

Three independent gates apply:

1. Manifest declaration (what the plugin asks for).
2. User-approved capabilities and exact command targets, bound to the
   installed package digest. Open Plugins → Installed plugins → Manage →
   Permissions → Review permissions. Enable the package separately.
3. Android permission, supported API, resource availability and, for
   protected operations, a current explicit user action.

Declaring a capability does not grant Android permission. Installing a
package does not mean activation. Even when a grant was accepted earlier,
the engine rechecks authority at use. On updates, unchanged grants may
be preselected in the review, but new permissions require explicit
approval. Revocation/lock/unload retire the relevant resources and calls.

There is no general requestPermissions() or isPermissionGranted() API in
JavaScript. Android system consent is handled by the host. Guide the user
to the relevant trusted settings if functionality is unavailable.

| Feature | Additional Android/user authorization |
| --- | --- |
| Edge regions / physical shortcuts | Active EdgeZ accessibility host; supported physical input; explicit capture grants |
| Notifications | Android notification listener access |
| Contacts | Android Contacts permission; on-demand catalog only |
| Bluetooth status (API 31+) | BLUETOOTH_CONNECT where needed |
| Camera | Android CAMERA; visible user-started session |
| Playback FFT / microphone | Android audio permission; microphone has distinct package grant and visible foreground start |
| Brightness / settings writes | Android Modify system settings where applicable |
| Real screen effects | Supported Android capture APIs, fresh MediaProjection consent |
| Frozen display / app snapshots | Separate WindowSnapshotService, supported API, explicit session |
| Home role | User selects EdgeZ as default Home app in Android |
| Obsidian document search | Explicit local document-folder consent, exact package approval |

Use the host's Permissions/Use plugin screens and Android settings.
Where supported, a visible screen-effect action can request the trusted
consent flow with edgez.screen.requestConsent("window" or "display") and
presentation.close() in the same response, with sdk.screen.effects approved
and a valid offered effect plan (screenConsent feature flag). A grant is not
a capture token. Never launch permission dialogs from an ambient event,
attempt to grant your own permissions, or call hidden APIs.

## 3. Read data without guessing

```js
function mediaLabel(request) {
    const reading = request.system.audio;
    const value = reading?.values?.mediaVolume;
    const min = reading?.values?.mediaMin;
    const max = reading?.values?.mediaMax;
    if (typeof value !== "number" || typeof min !== "number" ||
        typeof max !== "number" || max <= min) {
        return "Media volume unavailable";
    }
    return "Media volume: " + Math.round(100 * (value - min) / (max - min)) + "%";
}
```

This works in a callback that actually receives the granted snapshot.
Values may be absent, partial, permission_required or unavailable. Zero
is valid. Check status and the existence/type of each field. Some lean
presentation requests intentionally omit general system readings.

Readings are data, not methods on an Android object. The engine can send
coalesced changes after an explicit activation-time subscription, e.g.
edgez.events.subscribe("kernel.system.power"), with sdk.system.power
approved. Do not subscribe just to maintain a search index. Private
contacts, notifications, shortcuts and documents use scoped on-demand
catalog APIs, not general ambient subscriptions.

## 4. Invoke existing actions

Use exact IDs and the descriptor's argument names/types:

| Command ID | Example args | Capability |
| --- | --- | --- |
| android.launch | {value:"com.android.settings"} | command.android |
| android.home | {} | command.android |
| audio.volume-up | {stream:"MEDIA"} | command.audio |
| audio.set-volume | {percent:35} | command.audio |
| display.set-brightness | {percent:40} | command.display |
| android.set-timer | {seconds:120,label:"Tea"} | command.android |
| android.set-alarm | {hour:8,minute:30,label:"Alarm"} | command.android |

These are request schemas, not promises that every device supports the
effect. percent is an integer 0..100. The absolute volume setter currently
uses media; do not pass stream to audio.set-volume. The timer range is
1..86400 seconds, alarm hours 0..23/minutes 0..59. App launching requires
an actual launchable package. Supported Android intents/URI and integrations
have restricted arguments; see [uri.md](uri.md). android.copy is Android's
focused-node accessibility copy action, not an arbitrary clipboard writer.

Complete src/main.js for the manifest above:

```js
edgez.define({
    activate() {
        edgez.commands.register("quiet", "Set media volume to 35%");
    },
    command(request) {
        if (request.name === "quiet") {
            edgez.commands.invoke("audio.set-volume", {percent: 35});
        }
    },
    event(request) {
        if (request.name === "kernel.presentation.open") {
            const values = request.system.audio?.values;
            const volume = values?.mediaVolume;
            const min = values?.mediaMin;
            const max = values?.mediaMax;
            const body = typeof volume === "number" &&
                typeof min === "number" && typeof max === "number" && max > min
                ? "Media volume: " + Math.round((volume - min) * 100 / (max - min)) + "%"
                : "Media volume unavailable";
            edgez.presentation.render("Volume demo", body, [], [
                {id: "quiet", label: "Set to 35%"},
                {id: "close", label: "Close"}
            ]);
        } else if (request.name === "kernel.presentation.action") {
            if (request.args.action === "quiet") {
                edgez.presentation.close();
                edgez.commands.invoke("audio.set-volume", {percent: 35});
            } else {
                edgez.presentation.close();
            }
        }
    }
});
```

The exported command ID is plugin-volume-demo.quiet. The manifest need
not include its own command just to register it. The host can discover it
for user bindings if the caller is allowed. A different plugin must request
the exact exported ID and dependency/optional provider.

For typed command arguments, declare fields during activate:

```js
edgez.commands.register("set-level", "Set level", {
    level: {type: "number", required: true}
});
```

In command(request), read request.args.level and validate meaningful
business bounds before requesting an effect. SDK scalar types are text,
boolean, integer and number. Unknown fields and invalid types are rejected.
Do not attempt to register other owners' IDs or reserved open-panel/arm-path.

For a discoverable list in an explicitly opened presentation, request
sdk.commands.discover and call edgez.presentation.catalog with commands
enabled. Only already approved and available commands are returned.
The catalog event contains JSON args.commands, pagination metadata and,
for options.checks, args.commandsAvailable. This is a point-in-time display
hint, not a new grant. See [SDK reference](README.md) for catalog details.
For a cross-app floating panel, the host registers owner.open-panel
when supported and exported. It requires an actual user-action proof.

All calls queue operations for the host to validate after the callback.
invoke() returns void, not a Promise or a synchronous success result.
A successful dispatch does not prove that the external app completed an
action. Catching a JS exception cannot catch a later host rejection.
Read actual state again when appropriate; do not retry an uncertain
side effect. Current host can fail the runtime on invalid/denied operations;
keep expected unsupported operations out of the batch and show guidance.

## 5. Declare dependencies

For a consumer of plugin-brightness, edit the existing manifest fields:

```json
{
  "capabilities": ["sdk.runtime", "sdk.commands", "sdk.display.output"],
  "commands": ["plugin-brightness.set-level"],
  "dependencies": {
    "plugin-brightness": "0.1.4"
  }
}
```

This is a manifest fragment. It requires the installed provider version
to be at least 0.1.4 (bounded major.minor.patch numeric comparison).
SDK v1 does not implement npm, caret/tilde ranges or version expressions.
The provider must also be selected, reviewed and active before its
dependent runs. The engine rejects missing/incompatible dependencies
and cycles; it does not fetch or silently enable dependencies.

Cross-plugin call, from an appropriate user-driven callback:

```js
edgez.commands.invoke("plugin-brightness.set-level", {level: 0.4});
```

This particular provider accepts a normalized logical value 0..1, not
the stock display.set-brightness integer percentage. Read provider docs
for exact semantics.

**Important:** approval of the provider command alone is not sufficient.
The example includes sdk.display.output because the caller must also
approve the inherited authority of the provider's display operation.
The engine checks the entire call chain. A provider cannot lend its
capabilities or use another plugin to bypass the caller's permissions.
A provider invoking another command likewise needs that exact command
and capability on the relevant principals. Review the provider's required
effect grants, OS permissions and live availability before calling.

For an integration that must work without the provider, use instead:

```json
{
  "capabilities": ["sdk.runtime", "sdk.commands", "sdk.display.output"],
  "commands": ["plugin-brightness.set-level"],
  "dependencies": {},
  "optionalCommandProviders": ["plugin-brightness"]
}
```

An optional provider does not impose a required lifecycle dependency or
minimum version. It still needs exact grants and compatibility handling.
Never put the same provider in both lists. An approved optional command
whose provider is unavailable is normally a no-op; this is not a
general exception handler for invalid arguments or denied effects.
Use available-command discovery for visible choices, not a provider name
or approvedOptionalCommands alone as evidence of liveness. The latter is
an advisory snapshot of approved optional targets, not proof of readiness.

These dependencies refer to EdgeZ plugin packages and their command
contracts, not JavaScript module imports. Runtime require/import of an
external library, Android service or npm package is not supported.
Keep your own helper code in the single built script.

## 6. Develop safely

- Keep activate declarative (register commands, subscribe, declare permitted
  resources); do not perform irreversible effects during a live-update trial.
- User input and callbacks are revision/generation-scoped. Do not cache
  action authority, assume a callback will be delivered or replay a failed
  command.
- Use volatile state for temporary interaction, not JS globals across
  callbacks. Use explicitly granted private storage only when necessary.
- The host owns cleanup, timers, deadlines and recovery. No guaranteed
  deactivate callback on a killed worker; never rely on JS cleanup alone.
- Verify with the CLI, synthetic fixtures and a consented device test.
  See [developing.md](developing.md) and [publishing.md](publishing.md).
