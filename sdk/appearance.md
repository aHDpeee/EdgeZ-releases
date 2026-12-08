# CSS snippets and plugin appearance

## What works today

The host implements local CSS files, a bounded typed CSS compiler, theme
selection, ordered snippets, enabled flags, per-owner scope, a sample
preview and validated KDL/asset save. This is inspired by Obsidian, but
it is not full web CSS.

| Renderer / surface | Current CSS coverage |
| --- | --- |
| Native compatibility Spotlight (owner spotlight) | Typed style applied to panel, title, editor, status and result states |
| Compatibility Spotlight HTML result rows | Host-generated HTML + canonical CSS and validated PNGs; not arbitrary plugin HTML |
| Regular SDK text HUD | Package styles.css, user theme and enabled scoped snippets through native adapter |
| Compact HUD (e.g. Status Bar) | Fixed strip/row rendering overrides many ordinary style properties |
| Shared JS floating panel (Spotlight, QS, notifications) | No CssEngine/StyleSnapshot integration yet; native layout/appearance settings |
| Compose activity / Home / Niri cards / settings | No general CSS integration; native controls and selected appearance options |
| Canvas/effect sessions | Dedicated geometry, uniforms and native rendering; not CSS-styled DOM |

This distinction matters: a snippet can pass validation and change the
sample preview but not affect the current JS Spotlight. The previous
compatibility implementation is not proof of CSS support in the new
renderer. Physical Xiaomi styling/latency acceptance remains open.

## User snippets

In the app, use Configuration → Appearance → Appearance files (also searchable in
settings). Under Local files, add or import a CSS file, select it as a
snippet, set scope and enabled state, move it up/down, preview, then
Review and save. Use the existing linked configuration root with flat
themes/ and snippets/ folders for explicit Reload CSS from folder.
The reload captures a validated snapshot; it is not a continuous watcher
or an unrestricted folder bridge. Missing referenced files and invalid
enabled CSS reject the update. Disabled drafts are inert.

Example snippets/compact.css:

```css
:root {
    --accent: #FF5500;
    --row-padding: 6px;
    --font-text-size: 15px;
}

.result {
    border-radius: 8px;
    padding: 6px;
}

.result.selected {
    background-color: #402000;
    color: #FFFFFF;
}
```

Matching KDL example:

```kdl
appearance {
    theme "default"
    accent "#FF5500"
    snippet "compact" enabled=true scope="spotlight"
}
```

Use scope="spotlight" for the native compatibility renderer;
scope="plugin-spotlight" identifies the actual script package, whose
panel is not yet CSS-connected. Use a matching owner ID for regular SDK
HUDs, or global for all supported renderers. Only admitted registered
scopes are eligible. Profiles may carry their own selection/order.

## CSS cascade

Built-in defaults → package styles.css → selected theme → enabled snippets
in KDL order. Later layers override earlier layers. Within a layer,
specificity and source order resolve supported selectors. Variables
resolve against the final root cascade; cycles and type errors reject the
style. The engine retains last-good style/defaults on rejection.

Supported selectors:
:root, .theme-dark, .theme-light (variables);
.panel, .title, .search, .search.focus, .status, .result,
.result.selected, .result.disabled, .result.selected.disabled.

Supported properties and limits:

| Property | Values |
| --- | --- |
| background-color, color, border-color | opaque #RGB or #RRGGBB; typed var(--name) |
| padding | 0..32px |
| border-radius | 0..48px |
| border-width | 0..4px |
| font-size | 12..28px |
| font-weight | 400, 600, 700 |
| background-image | bounded local PNG on supported result target, or none |

Variables: --background-primary, --background-secondary, --text-normal,
--text-muted, --accent, --interactive-accent, --background-modifier-border,
--background-modifier-hover, --background-modifier-active,
--panel-padding, --row-padding, --panel-radius, --input-radius,
--border-width, --font-text-size, --font-small-size, --font-title-size,
--font-weight. Native dp/sp conversion and contrast safety may change the
visual result; no claim that every variable is consumed by every surface.

No arbitrary selectors, layout/flex/grid, transforms, animations, @import,
remote URLs, JavaScript, or arbitrary CSS variables. Use exact var(--name),
not arbitrary expressions or fallback values. Comments are supported.
Unsupported declarations reject the active stylesheet rather than silently
acting like full browser CSS. CSS files: 64 KiB each, at most 32 files /
256 KiB user CSS aggregate; bounded rule/declaration counts apply.

## Package-authored styles

A plugin project may include a root styles.css and assets/ images.
They are packaged alongside main.js and manifest.json. The engine
scopes the style and resources to the exact admitted digest and owner.
No new permission is granted by a style. Example for a regular text HUD:

```css
.panel { background-color: #171717; border-radius: 12px; }
.result { color: #FFFFFF; padding: 6px; font-size: 14px; }
```

Package-owned background PNGs can be referenced by exact owned paths,
e.g. .result { background-image: url("assets/icons/panel.png"); }.
User themes/snippets can use imported assets/user/<id>.png. The two
namespaces are isolated; a user snippet cannot open arbitrary package or
filesystem paths. Strict static noninterlaced 8-bit RGB/RGBA PNG, max
512x512, 256 KiB per file, eight candidates / 1 MiB total per namespace.
A file merely admitted into a package is not necessarily rendered.

For working sample code see [interfaces.md](interfaces.md). CSS cannot
control capture/input ownership, permissions, screen bounds, protected
host chrome, emergency exit, or execute a command.

## Planned integration

The next step is a shared host-side StyleSnapshot adapter for the new
floating panel and Compose presentation renderers, not a per-plugin CSS
parser. Resolve the same owner/digest-bound style, keep host-owned
components separate, apply semantic tokens consistently to actual
result/field/tile/card controls, and add explicit support declarations.
Retain last-good styles and avoid recompiling on every keystroke.
Verify live updates, scope, theme precedence, malformed input, recovery,
keyboard focus and physical rendering. Arbitrary plugin HTML/CSS and DOM
are future design questions, not implemented functionality.
