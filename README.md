# EdgeZ — Android preview releases

![EdgeZ — Your Android. Your rules.](media/social-preview.png)

**A modular Android desktop environment for your own interaction workflow.** Search, gesture bindings, virtual workspaces and optional JavaScript/TypeScript plugins — without root.

[![Download Android APK](https://img.shields.io/badge/Download-APK-FF7028?style=for-the-badge&logo=android&logoColor=white)](https://github.com/aHDpeee/EdgeZ-releases/releases/latest)
[![Developer SDK](https://img.shields.io/badge/Developer-SDK-232323?style=for-the-badge)](sdk/README.md)
[![Website](https://img.shields.io/badge/EdgeZ-Website-555555?style=for-the-badge)](https://ahdpeee.github.io/EdgeZ-releases/)

[![Engine release](https://img.shields.io/github/v/release/aHDpeee/EdgeZ-releases?label=engine)](https://github.com/aHDpeee/EdgeZ-releases/releases/latest)
![Android 9+](https://img.shields.io/badge/Android-9%2B-3DDC84)
![No root](https://img.shields.io/badge/root-not%20required-blue)
[![Downloads](https://img.shields.io/github/downloads/aHDpeee/EdgeZ-releases/v0.1.29/EdgeZ.apk?label=v0.1.29%20APK%20downloads)](https://github.com/aHDpeee/EdgeZ-releases/releases/tag/v0.1.29)
![Engine source](https://img.shields.io/badge/engine-closed--source-555555)
[![SDK license: MIT](https://img.shields.io/badge/SDK%20license-MIT-blue)](sdk/LICENSE)
[![SDK CI](https://github.com/aHDpeee/EdgeZ-releases/actions/workflows/sdk-ci.yml/badge.svg)](https://github.com/aHDpeee/EdgeZ-releases/actions/workflows/sdk-ci.yml)
[![Latest APK scan status](media/virustotal.svg)](https://github.com/aHDpeee/EdgeZ-releases/releases/latest)

Download the latest signed preview from [Releases](https://github.com/aHDpeee/EdgeZ-releases/releases/latest). Install over an existing **release-key** build (including local 0.1.27 or 0.1.28) to keep its data. Android may require approval for sideloading.

**Coming from public 0.1.16?** It was debug-signed, so Android cannot update it in place with the new release-key APK. See the [backup and migration steps](https://github.com/aHDpeee/EdgeZ-releases/releases/tag/v0.1.29#install-or-update) before removing anything. Do not remove a working installation until you have a verified external export.

## APK verification

[Latest release checksums](https://github.com/aHDpeee/EdgeZ-releases/releases/latest/download/SHA256SUMS). If a release has a VirusTotal report, it is listed with that release's assets. A scan only applies to the exact APK checked.

**EdgeZ v0.1.16:** [VirusTotal report](https://www.virustotal.com/gui/file/8be2d4f9213bd36cec727f4fce41432fc096d395976618c1dd51676165152eb5/detection) — 0/65 detections, independently retrieved through the VirusTotal API (analysis 2026-12-08 12:15 UTC). Two engines timed out and six could not process the file type. This is a version-specific scan snapshot, not a guarantee of safety.

SHA-256: `8be2d4f9213bd36cec727f4fce41432fc096d395976618c1dd51676165152eb5`

[Release checksums](https://github.com/aHDpeee/EdgeZ-releases/releases/download/v0.1.16/SHA256SUMS). Verify the APK against its published checksum before installation.

## Support development

Voluntary donations help support EdgeZ development and testing. Donations do not unlock features or grant special access.

[![Donate via T-Bank (RUB)](https://img.shields.io/badge/DONATE-T--BANK-FFDD2D?style=for-the-badge&labelColor=242424&logoColor=black)](https://t.tb.ru/pm_short/3sNBANyqZbJ)
[![Donate via Crypto Bot (Telegram)](https://img.shields.io/badge/DONATE-CRYPTO%20BOT-229ED9?style=for-the-badge&labelColor=242424&logo=telegram&logoColor=white)](https://t.me/send?start=IVFDAIEiJCrW)

## Explore EdgeZ

A modular Android interaction environment. Search, gestures, keyboard shortcuts, configurable controls and virtual workspaces work through a shared plugin engine.

On Android 15 and later, Home can show launchable apps from a visible, active Android Work Profile. A briefcase distinguishes the work copy from the personal one. EdgeZ does not gain access to work app data.

### Promotional illustrations

<p align="center">
  <a href="media/posters/spotlight-plugins.png"><img src="media/posters/spotlight-plugins.png" alt="Spotlight and modular plugins concept illustration" width="64%"></a>
  <a href="media/posters/gestures.png"><img src="media/posters/gestures.png" alt="Gestures concept illustration" width="32%"></a>
</p>

[Full EdgeZ promotional overview](media/posters/overview.png).

*English promotional concepts (AI-generated), not actual UI captures. See the real interface below.*

### Real device screenshots

Real Xiaomi captures. The illustrated settings home is a development capture of the new gallery; the other screenshots show earlier EdgeZ versions. See the [gallery and artwork credits](media/README.md).

| Spotlight | Gestures |
|---|---|
| <a href="media/screenshots/spotlight.png"><img src="media/screenshots/spotlight.png" alt="Spotlight" width="310"></a> | <a href="media/screenshots/gestures.png"><img src="media/screenshots/gestures.png" alt="Gestures" width="310"></a> |

| Action bindings | Gesture practice |
|---|---|
| <a href="media/screenshots/gesture-bindings.png"><img src="media/screenshots/gesture-bindings.png" alt="Action bindings" width="310"></a> | <a href="media/screenshots/gesture-practice.png"><img src="media/screenshots/gesture-practice.png" alt="Gesture practice" width="310"></a> |

| Modular plugins | Quick Settings |
|---|---|
| <a href="media/screenshots/plugins.png"><img src="media/screenshots/plugins.png" alt="Modular plugins" width="310"></a> | <a href="media/screenshots/quick-settings.png"><img src="media/screenshots/quick-settings.png" alt="Quick Settings" width="310"></a> |

| Niri Workspaces | Settings |
|---|---|
| <a href="media/screenshots/niri.png"><img src="media/screenshots/niri.png" alt="Niri Workspaces" width="310"></a> | <a href="media/screenshots/settings.png"><img src="media/screenshots/settings.png" alt="Illustrated EdgeZ Settings home" width="310"></a> |

### Audio Visualizer

Turn your screen edges into a live, customizable audio spectrum. Choose playback audio or microphone input, configure colors, frequency ranges and strip size, and control playback visualization through approved gestures and commands. Microphone use requires explicit Android consent; playback support depends on the device and audio route. Real-device screenshot coming soon.

[Full screenshot gallery](media/README.md). Niri shows virtual workspaces, not privileged Android task management.

## Plugin directory

[Explore the 16 official plugins and propose your own](catalog/README.md). The web directory is informational; importing and approving packages remain explicit actions in EdgeZ.

## Build your own plugins

**Your ideas, your plugins.** EdgeZ is designed to make small custom extensions easy to create — by hand or with an AI coding assistant (vibe coding).

- Write a plugin in JavaScript or TypeScript using the EdgeZ SDK.
- Define actions, settings, panels and supported Android interactions through the shared API.
- Package it as a `.edgez` file and import it into the app. No rebuilding the engine or Android SDK required for ordinary script plugins.
- Test locally, review the exact requested permissions, and share your plugin through GitHub Releases if you wish.

**[Developer SDK and documentation — public preview](sdk/README.md)** · [Quickstart](sdk/developing.md) · [Download SDK](https://github.com/aHDpeee/EdgeZ-releases/releases/tag/sdk-v0.1.16-r2).

The SDK includes starter templates, a CLI for packaging and validation, TypeScript definitions, examples, and API guides. Create a minimal panel with Python 3.10+ and Node.js 20+ (no Gradle or Android SDK):

```sh
python3 edgez.py create my-panel --id plugin-my-panel --template panel
python3 edgez.py package my-panel --out my-panel.edgez
```

Run these commands from the extracted SDK directory. Import the resulting package in **Plugins → Add plugins → Import ZIP**, review its permissions, enable it, and open its panel. AI-generated code still needs testing and permission review. The engine remains closed-source. The SDK is [MIT-licensed](sdk/LICENSE); the license does not cover the engine or official plugin packages. See [distribution notice](sdk/NOTICE.md).

EdgeZ checks this repository when its settings app is opened. The APK signature must match the installed app. Official plugin code is bundled in the signed APK; existing plugin configuration and previously approved permissions are retained, and new permissions are not granted automatically.

These are experimental owner-distributed builds, not a Play Store release. Some Android/HyperOS features require explicit permissions and physical-device verification. Engine source and development history are not distributed here. Plugin archives and binaries are supplied without an open-source license except for separately identified third-party components.

Never upload device data, private settings, signing keys or credentials here.

## Roadmap and distribution

[Public roadmap](ROADMAP.md) · [Distribution and licensing status](DISTRIBUTION.md).

## Community and support

[Contributing and plugin proposals](CONTRIBUTING.md) · [Report a bug or suggest a feature](https://github.com/aHDpeee/EdgeZ-releases/issues/new/choose) · [Discussions](https://github.com/aHDpeee/EdgeZ-releases/discussions) · [Security reporting](SECURITY.md).

## Community directory and recommendations

[Browse plugins](catalog/index.json) · [Recommendations & inspiration](catalog/recommendations.json) · [Plugin submissions](https://github.com/aHDpeee/EdgeZ-releases/issues/new?template=plugin_proposal.yml). This is the single maintained public distribution repository; independent authors host their own releases. Catalog listings do not authorize execution or guarantee safety.
