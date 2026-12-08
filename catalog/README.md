# EdgeZ plugin directory

Canonical app-readable catalogs: [plugins](index.json) and [recommendations](recommendations.json). The maintained preview packages are now hosted in [EdgeZ-releases](https://github.com/aHDpeee/EdgeZ-releases/releases/tag/plugins-2026.12.08-r2). The old EdgeZ-catalog endpoint remains a frozen compatibility source for older clients. New proposals belong in this repository.

The revision-3 plugin index records an explicit same-owner repository transfer from revision 2: all thirteen package versions, asset names, tag, sizes, SHA-256 and license fields are unchanged; only the publisher repository slug changes. It does not transfer installed grants or saved update sources. The validator continues to reject future unreviewed publisher transfers. Recommendations retain their original revision and exact bytes.


Explore the 16 official packages distributed with EdgeZ 0.1.16, and propose independent extensions for future review.

[Download the official bundle](https://github.com/aHDpeee/EdgeZ-releases/releases/download/v0.1.16/EdgeZ-plugins.zip) · [SDK quickstart](../sdk/developing.md) · [Publishing guide](../sdk/publishing.md)

## Official packages

The following versions and descriptions are taken from the published archive, whose SHA-256 matches GitHub's release asset digest. Individual package digests are recorded in [official.json](official.json).

| Plugin | Version | Description |
|---|---|---|
| Alphabet Home | 0.1.16 | Alphabetical home screen with dual-sided continuous letter selection and groups. |
| Audio Visualizer | 0.2.5 | Adaptive mirrored spectrum from playback or microphone. |
| Automate Bridge | 0.1.3 | Named, explicitly configured outbound Automate flows and broadcasts. |
| Extended Brightness | 0.1.4 | Script-owned nonlinear display response and bounded color veil. |
| Floating camera | 0.1.2 | Rounded square camera preview, swipe camera selection, rotary shader cycling and tap-to-save filtered photos. |
| Focus Mode | 0.2.6 | Timed fullscreen focus session with configurable rotary action selector. |
| Gestures | 0.7.8 | Experimental script-owned edge gestures using the shared SDK. |
| Hotkeys | 0.1.4 | Independent physical keyboard shortcuts, default remaps and sequences. |
| Interaction Mode | 0.2.2 | One-shot real screen inspection with laser, pinch, pan and rotary shader selection. |
| Niri Workspaces | 0.3.15 | Virtual horizontal app strips and dynamic workspaces, direct navigation and workspace picker. |
| Notifications | 0.1.6 | Active Android notifications, local text filtering, tap to open and hold to dismiss. |
| Quick Settings | 0.1.10 | Rounded stateful control center with direct supported toggles, separate tap/hold targets, sliders and explicit system fallbacks. |
| Screen Shaders | 0.3.6 | Script-owned effect chains for explicitly consented real screen pixels. |
| Spotlight | 0.4.33 | Search apps and reviewed commands across EdgeZ plugins; typed argument entry and explicit command execution. |
| Spotlight · Obsidian | 0.1.1 | Optional URI command provider for opening, searching and creating Obsidian notes in configured vaults. |
| Status Bar | 0.1.9 | Multi-row status HUD with 113 individually selectable Android information fields and adjustable camera/island exclusion. |


## Independent community plugins

No third-party packages have been accepted into this directory yet. Publish your own plugin in your repository and [submit a plugin proposal](https://github.com/aHDpeee/EdgeZ-releases/issues/new?template=plugin_proposal.yml).

For review, provide a public source repository, release asset, SHA-256, license, compatible engine versions, required permissions, and evidence of safe activation and disable/revoke behavior.

Listings are informational. They do not grant permissions, certify security, or automatically add plugins to the app's official update channel. The existing app supports explicit third-party GitHub release import; this directory does not change that implementation.

The closed-source engine, developer SDK, and third-party components have separate distribution terms. See [distribution status](../DISTRIBUTION.md).
