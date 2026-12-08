# Contributing to EdgeZ

EdgeZ is a closed-source Android engine with a publicly available developer SDK. This repository welcomes reproducible bug reports, feature proposals, documentation corrections, SDK feedback, and independent plugin projects. It does not contain the Android engine source.

## Start with a plugin

Read the [SDK quickstart](sdk/developing.md), [Android access and permissions](sdk/android-access.md), [interface contract](sdk/interfaces.md) and [publishing guide](sdk/publishing.md). Use JavaScript or TypeScript and give your plugin a stable ID. A minimal script plugin does not require the Android SDK or Gradle.

Run local validation and test on a device with the required permissions. Test disabling and revoking the plugin, too. AI-assisted code is welcome; the author is responsible for reviewing its behavior, dependencies, permissions and provenance.

## Propose a plugin

Publish your own `.edgez` release with a checksum, explicit license, documentation and compatibility information. Use the plugin proposal issue template if you want to propose inclusion in the official catalog. A proposal does not imply official approval, automatic installation or execution grants.

## Documentation and SDK feedback

Open a focused issue or pull request with a clear explanation and relevant tests. Discuss substantial code changes before investing in them. SDK contributions are submitted under [MIT](sdk/LICENSE); retain copyright and license notices and submit only material you are entitled to license. The engine and official packages outside the SDK are not covered by MIT.

## Bug reports

State the engine and plugin versions, Android version, device model, steps to reproduce, expected result and actual result. Remove personal data, notifications, private configuration, credentials and signing material. Report security issues through [private vulnerability reporting](SECURITY.md), not public issues.
