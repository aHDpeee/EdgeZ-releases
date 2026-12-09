# Build an EdgeZ plugin with a coding agent

Anyone can start with an idea and turn it into a personal plugin. An EdgeZ
plugin is a single JavaScript or TypeScript script packaged with a manifest.
You can build one from this public SDK without access to the Android engine
source, Gradle, or the Android SDK.

## A starter request

> Use the public EdgeZ SDK to make a local floating panel with a button that
> changes a message. Start from the JS panel template. Do not request device
> data, persistent storage, capture, or background access. Build and validate
> the .edgez, list the requested capabilities, and give me the steps to try it
> on my phone. Do not install or publish it.

You can swap in your own idea, such as a small calculator or a personal
shortcut panel. State what opens it, what it shows, and what should happen
when each control is used. If it needs an Android action or another plugin,
check [Android access](android-access.md) before choosing permissions.

## From idea to a local test

Use Python 3.10+ and Node.js 20+. From the public repo root:

```sh
python3 sdk/edgez.py create my-panel --id plugin-my-panel --template panel
python3 sdk/edgez.py package my-panel --out my-panel.edgez
python3 sdk/edgez.py validate my-panel.edgez
```

With the [standalone SDK archive](https://github.com/aHDpeee/EdgeZ-releases/releases/tag/sdk-v0.1.16-r2),
run the same commands from the extracted SDK directory using `edgez.py`
instead of `sdk/edgez.py`. Plain JS needs no npm install. To use TypeScript,
see the pinned compiler setup in [Developing](developing.md).

The command creates a project with `manifest.json`, `README.md`, and
`src/main.js`. Look at [the panel template](templates/panel.js): it handles
the host's panel-open and button-action callbacks. The starter needs
`sdk.runtime`, `sdk.commands`, `sdk.ui.panel` and `sdk.ui.presentation`;
it requests no device data or persistent storage. The host supplies its
reserved `plugin-my-panel.open-panel` action. Change the project source,
then package to a fresh output filename to keep evidence of each build.

On Android: **Plugins → Add plugins → Import ZIP**. Pick the `.edgez`,
review the package and exact requested access, enable it, then use
**Use plugin → Open floating panel**. Check **Say hello**, **Close**, and
**Back**. A CLI pass verifies format, metadata and build checks; it does not
prove the plugin behaved on a device. For linked-folder previews and updates
see [Package format](packages.md) and [Developer refresh](developing.md#developer-refresh).

## Constraints to keep in view

- One synchronous script using `edgez.define`. The host evaluates a fresh
  QuickJS context for each callback; use SDK state if the next callback needs
  a value. No Node/browser runtime, module loading, or arbitrary network calls.
- A manifest request, runtime feature flag, and explicit approval are
  different things. Verify support on the target engine and ask only for the
  exact capabilities and commands used. Do not claim approval or execution
  from an archive hash or successful CLI validation.
- Keep generated examples and screenshots synthetic. Do not package private
  KDL, user data or secrets. Preserve license notices for copied SDK template
  code and third-party material. Distribute your own code under a license
  you chose; the SDK's MIT license does not apply to the engine APK.
- To share a plugin, attach its validated `.edgez` and SHA-256 to a stable
  public GitHub release. People can choose to import or find it from its
  repository. No catalog listing or official signature is required for
  personal use. Publishing does not approve or activate it on anyone's phone.
  See [Publishing](publishing.md).

## Primary references

| For | Read |
| --- | --- |
| API contract and compatibility | [SDK v1](README.md), [TypeScript declarations](types/edgez.d.ts) |
| Project, CLI and packaging | [Developing](developing.md), [Package format](packages.md), [Manifest schema](manifest.schema.json) |
| Panels, settings and styling | [Interfaces](interfaces.md), [Appearance](appearance.md), [Panel template](templates/panel.js) |
| Android data and other providers | [Android access](android-access.md), [System information](system-info.md), [URI routing](uri.md) |
| Sharing and licensing | [Publishing](publishing.md), [SDK license](LICENSE), [Distribution notice](NOTICE.md) |

## Show your plugin in Discovery

EdgeZ 0.1.29 and later can display the `README.md` included in your `.edgez` package. Start with what the user can do, one testable first-use example, then permissions and limits. Write Markdown headings, short paragraphs and lists; do not rely on HTML or scripts.

- For an image, put a PNG, JPEG or WebP under `assets/` and add a standalone line like `![Result after changing A](assets/graph.png)`. Keep each image at most 1 MiB, at most 1600 px per side and at most one megapixel in total. Remote images are not loaded.
- For a video, put a standalone named link to the public example, using a standard YouTube watch or short URL, or a Vimeo video URL. EdgeZ asks before opening it externally and does not autoplay it.
- Re-run the SDK packaging and validation commands after changes. For a published update, use a new version and follow the catalog review process: even README-only changes alter the package digest.
- Use only material you can redistribute; credit its source and license where required. Do not include real account or notification data in examples.
