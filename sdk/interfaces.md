# Plugin interfaces: current renderer contract

Plugins describe content in JavaScript/TypeScript. The engine renders it
using native Android Views for floating panels and Jetpack Compose for
activity/Home presentations. A plugin does not get a View, Compose
object, DOM, WebView, browser JavaScript environment or arbitrary HTML.
The fresh isolated QuickJS context is a logic runtime, not a UI process.

## 1. Choose a surface

| Surface | API / declaration | Current examples |
| --- | --- | --- |
| Screen inside EdgeZ | presentation.render + sdk.ui.presentation | Extended Brightness, plugin screens |
| Floating cross-app panel | presentation.render + sdk.ui.panel, sdk.ui.presentation, sdk.commands | Spotlight, Quick Settings, notifications |
| Home presentation | sdk.ui.home + presentation | Alphabet Home |
| Cards and overview | presentation.render, cards layout | Niri |
| Search/list | presentation.render, live input, list layout | Spotlight |
| Tile controls | tiles layout, sliders | Quick Settings |
| Wheel | wheel layout with bounded static effect preview | Shaders |
| Touch-through HUD | overlays.create/update/dispose + sdk.overlay | Status Bar, sample monitor |
| Own drawing surface | canvas.* + sdk.graphics and sdk.overlay | Canvas/shader recipes |
| Special session | session.open/close + specific grants | Focus, audio, camera, frozen screen |
| Settings | settings.schema.json and external KDL | Native host-generated forms and editors |

The engine chooses the destination and checks grants. A plugin does not
open arbitrary windows from an ambient event. Some surfaces have
additional Android permission/role requirements.

## 2. Render a panel

Use the panel starter:

```sh
python3 edgez.py create my-panel --id plugin-my-panel --template panel
python3 edgez.py package my-panel --out my-panel.edgez
```

The template handles kernel.presentation.open and
kernel.presentation.action. It renders a title, body, optional drawing
marks and action list. For example:

```js
edgez.presentation.render("My plugin", "Choose an action", [], [
    {id: "run", label: "Run", detail: "Do the task"},
    {id: "close", label: "Close"}
]);
```

Call this from an admitted presentation event, not at arbitrary activation.
On selection, request.args.action carries the chosen ID. Render the next
view or close. To dispatch a selected external effect, follow the
presentation/intent rules and close before the invocation when required.
The host owns the title/attribution, navigation, keyboard/IME, revisions,
busy state, cancellation and safe exit. Action IDs must be unique;
old rows cannot invoke after their revision is retired.

Supported render parameters and exact field shapes are in
[types/edgez.d.ts](types/edgez.d.ts). The current content validator permits:

- standard: at most 8 actions; list/cards/tiles: at most 32; wheel: 1..8.
- List groups, bounded paging callbacks, compact action rows, icons, app
  labels/cards and an optional text editor. Live text changes arrive as
  kernel.presentation.input (args.id, args.text).
- A standalone slider input or up to four inline action sliders in tiles,
  with no text input for inline sliders. Mixing a search list/live editor
  and inline sliders is **not implemented** yet.
- Card dismissal via a top-right close button or upward swipe, hold and optional triple-tap behavior subject to layout
  restrictions; virtual card removal does not imply Android task removal.
- A host-managed alphabet window for Home and static wheel previews.
- center/top/bottom/left/right placement; fullscreen only for cards
  without an editor. Nonblack background options are restricted to cards.

Use feature flags for newly added fields. Flags are compatibility hints,
not permissions. No CSS string or markup is a valid render argument.
Avoid using unbounded state or large rows; presentation and operation
wire limits apply even when individual field counts fit.

## 3. State, UI events and settings

Every callback is evaluated in a fresh JS context. Keep transient state
in edgez.state (JSON strings where useful). State is owner/generation
scoped; presentation-prefixed keys are cleared when the panel closes.
A render is a declarative snapshot, not an imperative tree of widgets.
Use stable row IDs and preserve the current search input/revision when
rerendering. The host controls scheduling and rejects stale submissions.

Settings are a separate contract. The optional settings.schema.json
declares bounded fields and sections, defaults, visibility conditions
and supported structured editors. The engine builds native settings UI
and validates writes to external per-plugin KDL. Read request.config,
provide a pure validate callback, and use the exact host configuration
transaction. Do not modify the grant/recovery interface. See
[developing.md](developing.md), [package format](packages.md) and the
existing maintained plugins for schema examples.

## 4. Graphics and appearance

Use bounded canvas marks and reviewed effect recipes on an owned surface.
A static effect preview is not a live capture. A real screen/camera/audio
session uses the dedicated host API and explicit authorization; no raw
pixels, microphone samples or Android handles are exposed to scripts.

[Appearance and CSS](appearance.md) explains what is genuinely styled.
The current CSS compiler is not a general browser CSS engine, and the
shared JS presentation renderers do not yet consume its output. The older
native compatibility Spotlight has a separate host-generated HTML renderer.
That renderer does not execute plugin-authored HTML or JavaScript.

## 5. Next design (not available in v1 today)

A shared semantic theme adapter for native/Compose panels, declarative
control descriptors, richer widget trees and eventually a constrained
HTML/CSS path should be unified under the same authorization and event
contract. Do not introduce a separate privileged browser/runtime.
Independent native fallback and trusted permission/recovery chrome must
stay available. New renderer features need measured latency, cleanup,
focus/IME and physical acceptance, not only a static preview.
