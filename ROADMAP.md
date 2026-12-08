# EdgeZ roadmap

EdgeZ is an Android desktop environment development preview, not a finished replacement for Android or SystemUI. The closed-source engine supplies permission-scoped actions and rendering; independently authored plugins extend the environment.

This is a directional roadmap, not a promise of delivery dates. Track changes in [releases](https://github.com/aHDpeee/EdgeZ-releases/releases) and discuss proposals in [issues](https://github.com/aHDpeee/EdgeZ-releases/issues) or [discussions](https://github.com/aHDpeee/EdgeZ-releases/discussions).

## Available in the public preview

- Signed engine APK and official plugin packages.
- Spotlight search and actions, edge gestures and keyboard bindings, and configurable Home.
- Niri virtual workspaces, Quick Settings and optional audio visualization.
- Developer SDK, JavaScript/TypeScript templates, package validation and documentation.
- Third-party plugin import with explicit permission review.

## Next: stability and device acceptance

- Measure Home cold/warm opening and scrolling latency on real devices using the [Home performance acceptance protocol](docs/testing/home-performance.md).
- Verify navigation recovery, Spotlight input, gestures, and update/configuration retention.
- Expand Android/OEM compatibility checks.
- Add a privacy-safe Audio Visualizer and Home screenshot gallery and short demos.

## Next: developer experience

- Refine the public SDK documentation and compatibility notes.
- Add useful starter examples, test fixtures and migration guides.
- Review SDK distribution licensing separately from the closed engine.
- Collect community plugin proposals; review provenance, permissions and device behavior.

## Longer-term exploration

- Curated community plugin directory and per-package discovery.
- More extensible appearance and interface composition.
- Stronger recovery, diagnostics and permission transparency.

Android restrictions remain in force. Niri manages virtual workspaces, not privileged operating-system windows or task termination. Some system-surface and audio features depend on permissions, Android versions and OEM behavior.
