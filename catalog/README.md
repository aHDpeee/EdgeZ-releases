# EdgeZ plugin directory

Canonical app-readable catalogs: [plugins](index.json) and [recommendations](recommendations.json). The maintained preview packages are now hosted in [EdgeZ-releases](https://github.com/aHDpeee/EdgeZ-releases/releases/tag/plugins-2026.12.08-r2). The old EdgeZ-catalog endpoint remains a frozen compatibility source for older clients. New proposals belong in this repository.

The revision-3 plugin index records an explicit same-owner repository transfer from revision 2: all thirteen package versions, asset names, tag, sizes, SHA-256 and license fields are unchanged; only the publisher repository slug changes. It does not transfer installed grants or saved update sources. The validator continues to reject future unreviewed publisher transfers. Recommendations retain their original revision and exact bytes.


Explore the 18 official packages distributed in the EdgeZ 0.1.29 bundle, and propose independent extensions for future review.

[Download the official bundle](https://github.com/aHDpeee/EdgeZ-releases/releases/download/v0.1.29/EdgeZ-plugins.zip) · [SDK quickstart](../sdk/developing.md) · [Publishing guide](../sdk/publishing.md)

## Official packages

Versions and hashes below match the separate 0.1.29 archive. The app-readable catalog above is a distinct update channel. A blank release stage does not mean stable. Individual package digests are recorded in [official.json](official.json). Open a plugin name for first-use steps and what access it needs.

| Plugin | Version | Stage | Description |
|---|---|---|---|
| [Advanced Calculator](plugins/plugin-spotlight-calculator.md) | 0.1.2 | — | Offline scientific calculator and single-variable graph panel. |
| [Alphabet Home](plugins/plugin-launcher.md) | 0.1.21 | — | Alphabetical home screen with dual-sided continuous letter selection and groups. |
| [Audio Visualizer](plugins/plugin-audio-visualizer.md) | 0.2.6 | — | Adaptive mirrored spectrum from playback or microphone. |
| [Automate Bridge](plugins/plugin-automate.md) | 0.1.3 | Beta | Named, explicitly configured outbound Automate flows and broadcasts. |
| [Extended Brightness](plugins/plugin-brightness.md) | 0.1.5 | — | Script-owned nonlinear display response and bounded color veil. |
| [Floating camera](plugins/plugin-floating-camera.md) | 0.1.2 | — | Rounded square camera preview, swipe camera selection, rotary shader cycling and tap-to-save filtered photos. |
| [Focus Mode](plugins/plugin-focus.md) | 0.2.6 | — | Timed fullscreen focus session with configurable rotary action selector. |
| [Gestures](plugins/plugin-gestures.md) | 0.7.9 | — | Experimental script-owned edge gestures using the shared SDK. |
| [Glowing [Demo]](plugins/plugin-glowing.md) | 0.1.0 | — | Experimental glow on a private EdgeZ demo canvas; no display capture. |
| [Hotkeys](plugins/plugin-hotkeys.md) | 0.1.4 | Beta | Independent physical keyboard shortcuts, default remaps and sequences. |
| [Interaction Mode](plugins/plugin-interaction.md) | 0.2.2 | Beta | One-shot real screen inspection with laser, pinch, pan and rotary shader selection. |
| [Niri Workspaces](plugins/plugin-niri.md) | 0.3.17 | — | Virtual horizontal app strips and dynamic workspaces, direct navigation and workspace picker. |
| [Notifications](plugins/plugin-notifications.md) | 0.1.6 | Beta | Active Android notifications, local text filtering, tap to open and hold to dismiss. |
| [Quick Settings](plugins/plugin-quick-settings.md) | 0.1.11 | Beta | Rounded stateful control center with direct supported toggles, separate tap/hold targets, sliders and explicit system fallbacks. |
| [Screen Shaders](plugins/plugin-shaders.md) | 0.3.6 | Alpha | Script-owned effect chains for explicitly consented real screen pixels. |
| [Spotlight](plugins/plugin-spotlight.md) | 0.4.37 | — | Search apps and reviewed commands across EdgeZ plugins; typed argument entry and explicit command execution. |
| [Spotlight · Obsidian](plugins/plugin-spotlight-obsidian.md) | 0.1.1 | — | Optional URI command provider for opening, searching and creating Obsidian notes in configured vaults. |
| [Status Bar](plugins/plugin-status-bar.md) | 0.1.10 | Beta | Multi-row status HUD with 113 individually selectable Android information fields and adjustable camera/island exclusion. |


## Independent community plugins

No third-party packages have been accepted into this directory yet. Publish your own plugin in your repository and [submit a plugin proposal](https://github.com/aHDpeee/EdgeZ-releases/issues/new?template=plugin_proposal.yml).

For review, provide a public source repository, release asset, SHA-256, license, compatible engine versions, required permissions, and evidence of safe activation and disable/revoke behavior.

Listings are informational. They do not grant permissions, certify security, or automatically add plugins to the app's official update channel. The existing app supports explicit third-party GitHub release import; this directory does not change that implementation.

The closed-source engine, developer SDK, and third-party components have separate distribution terms. See [distribution status](../DISTRIBUTION.md).
