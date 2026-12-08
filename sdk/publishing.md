# Publish a plugin

You do not need to modify the EdgeZ APK or submit your code to the engine
repository to distribute a third-party plugin.

## Third-party GitHub releases (supported now)

1. Build your plugin's source project with the SDK.
2. Increment manifest.json's version for a normal release.
3. Package and validate the final artifact:

```sh
python3 edgez.py package my-plugin --out my-plugin-1.0.0.edgez
python3 edgez.py validate my-plugin-1.0.0.edgez
sha256sum my-plugin-1.0.0.edgez
```

4. Publish a **non-draft, non-prerelease** release in a public GitHub
   repository with the .edgez file attached as a release asset. Use simple
   tags and filenames (letters, digits, dot, underscore and hyphen).
   Do not rely on GitHub's automatic source ZIP. Publish your own checksum
   alongside release notes, license, required engine/SDK version, permissions
   and known limitations.
5. In EdgeZ, open **Plugins → Add plugins → Browse plugins → Third-party
   GitHub source**. Enter owner/repository or the repository URL, select
   **Find releases**, choose the asset and **Download and review**.
   GitHub supplies a SHA-256 digest when available; otherwise the user
   must obtain the expected digest independently. The matching hash verifies
   bytes, not the publisher's identity. Confirm the exact package and grants.
   Save the repository if you want to return to it later.

The current browser queries the latest ten releases for a user-selected
repository, skips drafts/prereleases, and limits assets, sizes and network
destinations. It is not a global marketplace and does not index every
GitHub repository. Publishing alone does not make your package appear
automatically in everybody's app. The user must add/browse your repository
or import your package locally. A public curated directory is a proposed
future feature, not a current registration service.

Local development uses **Add plugins → Single folder** or **Linked sources**.
A folder contains built main.js and manifest.json, not the src/ project.
Review and activation are separate from discovery.

## Propose a plugin for inclusion

Authors are welcome to propose plugins in the EdgeZ release repository:
[open a plugin proposal](https://github.com/aHDpeee/EdgeZ-releases/issues/new).
You may also propose a change to the curated catalog when it exists.
For contributors with authorized source access, submit a focused pull
request against the engine checkout's plugins/ directory. Do not attach
private engine sources or assume public access to the private repository.

Include the package ID, source repository, release asset link, version,
SHA-256, license, purpose, required permissions and dependencies, SDK/engine
compatibility, synthetic screenshots and test evidence. Explain why each
permission is required and how to disable the plugin safely. The maintainer
reviews the proposal, source/licensing, security, compatibility and physical
behavior before adding a package to the maintained channel. A proposal is
not automatic inclusion, execution approval or an official signature.

## How packages are stored

- Source checkout: plugins/<name>/ is an independent project with
  manifest.json, src/main.js or src/main.ts, README.md, optional
  settings.schema.json, styles.css and assets.
- Built workspace: build/plugin-directory/<package-id>/ contains flat
  distribution files including main.js. Each directory is independent.
- Third-party distribution: one .edgez archive per plugin/version.
- Official releases: currently one EdgeZ-plugins.zip containing individual
  plugin-*.edgez archives and third-party notices. A separate signed
  plugin-release.apk contains metadata linking the compatible ZIP digest,
  size and immutable tag. The app downloads and verifies the entire
  bundle before offering individual package reviews. The plugins-latest
  release contains the small signed pointer only. Do not install it.
- APK assets: separate official .edgez payloads included under
  assets/official-packages/. Not a reason to grant/enable automatically.
- Device primary linked workspace: separate code directories and sibling
  KDL files; private selected/previous archives support execution/recovery.
  Local updates preserve settings and exact digest review.

Per-package downloads from a signed index and a community directory are
planned, not implemented; preserve the bundle as an optional offline
distribution path. Do not pretend a GitHub release URL alone is a global
catalog registration.

## Official maintained releases

The engine's configured official channel is
[EdgeZ-releases](https://github.com/aHDpeee/EdgeZ-releases/releases).
The separate **Browse official plugin releases** action reads a
certificate-matched metadata APK, checks engine compatibility and verifies
the immutable ZIP payload before offering review. It does not install the
metadata APK. This channel is maintainer-controlled; ordinary plugin authors
publish in their own repository. An author name in a manifest does not
admit a package to this channel.

This documentation describes the configured client and tooling, not a
live assertion that a particular release is currently published.

## Release checklist

SDK examples and templates are MIT-licensed. Include their copyright and MIT permission notice when redistributing copies or substantial portions; your own original plugin additions may use your chosen license. The generated starter README carries this notice. See [SDK LICENSE](LICENSE).

- Stable namespaced ID, incremented version, explicit license.
- Least privileges; declare optional providers only when necessary.
- README: purpose, controls, configuration, permissions, fallback and limits.
- Validate final bytes and run known-device tests, including disable/revoke.
- Attach the .edgez, checksum and changelog to an immutable release.
- Never ship personal KDL, screenshots containing private data, signing keys
  or credentials. Do not package executable dependencies outside the SDK.
