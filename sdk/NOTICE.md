# Distribution status

This directory is the public developer preview for EdgeZ engine 0.1.16 (SDK ABI v1). The engine is closed-source and is not included. EdgeZ-authored SDK materials are available here for plugin development and evaluation; no open-source license or general redistribution grant is implied. Third-party components retain their own licenses. A broader SDK redistribution license has not yet been selected. Authors choose the license for their own original plugin work.

The optional build-time TypeScript dependency is Microsoft TypeScript 5.9.3 (Apache-2.0), pinned in tooling/package-lock.json with registry integrity. It is installed from npm, not copied into the SDK archive or Android APK. See its included LICENSE.txt and third-party notices after installation. No runtime NPM modules or build-time scripts from plugin projects are executed.

The generated plugin template defaults to UNLICENSED unless its author explicitly selects a license. Plugin manifest author/license metadata is a developer declaration, not verified legal provenance.
