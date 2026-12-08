# Offline package previews

The host renders preview assets without executing JavaScript, CSS, shaders, remote images or HTML. The preview is never a grant or an activation. In the package review or installed package dialog, open Preview package.

## Optional distribution files

- README.md: native Markdown subset (headings, bullets, numbered lists, quotes, fenced code and plain text). Inline syntax including links, images and HTML remains literal/inert. Preview excerpt limited to 16,384 characters, 128 input lines, 512 characters per line. Control and bidi override characters are removed.
- preview.png, preview.jpg or preview.webp: first available in that order. Local static bitmap only, declared MIME must match decoder result, maximum 1 MiB compressed, 1,600 pixels per side and 1,048,576 total pixels. No animated GIF rendering. Unsupported images display an unavailable message. No network or file URLs.
- assets/preview.json: optional declarative simulated preview, strict format 1, maximum 8 KiB. For example:

~~~json
{
  "format": 1,
  "layout": "hud",
  "title": "System Monitor",
  "states": [
    { "label": "Sample", "lines": ["73% · 120 Hz"] },
    { "label": "Unavailable", "lines": ["Battery unavailable"] }
  ]
}
~~~

Only hud/panel layout, title up to 80 characters, one to four uniquely labelled states (label up to 32 chars), one to six literal text lines per state (120 chars each). No unknown fields, code, command IDs, resource URLs, variable interpolation, system data or HTML rendering. The native selector merely changes which supplied fictional strings appear. The host labels it a simulation, not proof of actual behavior. A malformed optional preview does not execute or invalidate an otherwise valid package; that preview is unavailable. Actual rendering and permissions remain separate.

See the [example index](examples/index.json), [Hello preview](examples/hello-preview.json), [System Monitor preview](examples/system-monitor-preview.json), and [package format](packages.md). Package preview support uses existing allowed README, bitmap and assets JSON paths; no change to CLI archive ABI.

## Bundled catalog index

The build-bundled index is strict JSON with format=1, positive revision, and entries (maximum 32) containing key, category, plugin id, stable package version and files. Each file mapping identifies an allowed distribution path, flat bundled asset source name and SHA-256 of exact source bytes. The host validates the entire index, case-insensitive source uniqueness, bounds (32 KiB index, 8 MiB aggregate source bytes), per-file hashes, and the final package manifest ID/version through normal Android admission. It is not a network trust root or a publisher signature. Build asset inclusion is explicit; when editing an example, bump its package version if its distribution changes, update the index revision and SHA-256 of changed files. There is no remote official endpoint yet.

The two bundled examples are 1.0.1 because their distribution now includes README and simulation files. An existing 1.0.0 install is not overwritten automatically. Explicit review, version pin and approval rules remain unchanged.
