# Plugin learning metadata (version 1)

Add an optional `lessons.schema.json` to the root of your plugin source
project, next to `manifest.json`. The current learning-capable host and SDK
CLI accept it in the packaged archive. Older hosts that do not recognize
this file reject the archive: keep a compatible package available separately.
The runtime SDK number has not changed because this file is host UI metadata,
not a new script API.

```json
{
  "version": 1,
  "lessons": [
    {
      "id": "start",
      "title": "Open the panel",
      "explanation": "Open the plugin settings to find its controls.",
      "question": "Where are the controls?",
      "choices": ["Plugin settings", "Android camera permission"],
      "answer": 0
    }
  ]
}
```

All fields are required; unknown fields, duplicate keys and duplicate lesson
IDs are rejected. The UTF-8 file is at most 32 KiB. It contains 1–8 lessons,
each with a lowercase ASCII ID matching `[a-z][a-z0-9-]{0,47}`, title
(80 UTF-16 code units), explanation (600), question (240), and 2–4 distinct
choices (120 each). Text is nonblank, without control or bidi override
characters. The zero-based answer is an integer within the choices.

Build, package and validate using the usual CLI. The exact metadata bytes
participate in the package digest. An update follows the existing review
policy; learning never approves it. The installed plugin details link to
Plugin lessons. The host clearly labels author-provided content as unverified
and only displays plain text, renders its own controls and compares answers.
No script callbacks, routes, URLs as clickable actions, HTML, permission
requests, live system state or commands are supported. Progress in this
initial SDK version is session-local and resets on leaving the learning page
or changing the package digest. A matching answer is not evidence that a
user can operate the actual feature.
