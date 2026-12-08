# EdgeZ URI and Automate integration

This document describes the existing engine ABI plus linked JS providers. EdgeZ 0.1.15 does **not** export a general edgez:// command endpoint. Do not use a hypothetical inbound URI to bypass the package permission model.

## Outbound URI commands

| Command | Arguments | Behavior |
|---|---|---|
| android.open-url | value: text | Opens an HTTP or HTTPS URL with Android ACTION_VIEW. |
| android.open-uri | value: text | Opens a URI with ACTION_VIEW; tel uses ACTION_DIAL, not direct calling. file, content, intent and javascript schemes are rejected. |
| android.intent | value: text | Opens a validated Android Intent URI. Subject to the host parser and target rules. |
| automate.open | none | Opens Automate. |
| automate.start-flow | value: text, extra: optional text | Starts the exact Automate flow statement, with optional payload. |
| automate.broadcast | value: action text, extra: optional text | Sends a package-targeted broadcast to com.llamalab.automate with string extra payload. |
| automate.broadcast-intent | value: text | Parses a broadcast Intent and restricts delivery to Automate. |

Every caller needs its reviewed exact command grant and capabilities. An accepted dispatch does not prove that the receiving app completed the operation.

The Automate flow URI must match `content://com.llamalab.automate.provider/flows/<number>/statements/<number>`. Obtain the real URI from Automate. Do not guess its IDs.

## Named Automate bridge

Configure the optional plugin-automate KDL:

```kdl
flow "work" "content://com.llamalab.automate.provider/flows/42/statements/1"
broadcast "refresh" "example.edgez.REFRESH"
```

Replace the example identifiers. After approving the provider and its commands in Spotlight, type `auto work`, `auto send refresh`, or `auto open`. Programmatic callers use plugin-automate.run-flow or plugin-automate.send-event with name and optional payload. Only configured aliases resolve to targets.

## Obsidian

The optional plugin-spotlight-obsidian supports official `obsidian://search`, `open`, `new`, `daily`, and `choose-vault`. Configure vault "My Vault" in provider KDL. Spotlight: obs search topic, obs open Note, obs new Note, obs daily, obs @work search topic, obs vaults. Names and paths are percent-encoded; creation never requests overwrite or append. On current development hosts, approved Spotlight document search can also search one explicitly linked Markdown folder locally (obs search and obs find); Obsidian remains the external open/search fallback. See https://help.obsidian.md/uri.

## Inbound Automate to EdgeZ

The audio-specific exported, explicitly scoped receiver is dev.edgez.AudioAutomationReceiver. It accepts action dev.edgez.action.TOGGLE_AUDIO_VISUALIZER and a string extra named token **only** after the user enables the audio automation grant in EdgeZ. Use the actual token displayed by the trusted UI; do not put it into shared logs or examples. It is bound to the approved package digest, rate-limited, and revocable. An ordered broadcast result is accepted/canceled dispatch, not capture completion. This audio receiver does not accept generic commands.

The current development host additionally supports a limited inbound action
receiver. In trusted package settings, review sdk.commands.external-trigger,
activate the integration, then create a route for one offered fixed action.
The UI shows the bearer credential once. Configure an explicit Automate
Broadcast send block with package dev.edgez, receiver class
dev.edgez.InboundAutomationReceiver, action dev.edgez.action.RUN_APPROVED_ACTION
and exactly one string extra token. Use the actual credential privately.
No action ID, URI, shell text, arbitrary arguments, data URI or capture
request is accepted. Volume and brightness routes fix their percentage
when created. The host permits at most eight routes, stores SHA-256 token
hashes, rate-limits accepted requests to one per 750 ms, and rechecks the
approved active digest, grant, unlocked state, safe mode and backend.
Revocation and package replacement invalidate routes. A bearer credential
authenticates possession, not the sender app identity. An ordered reply
reports acceptance/cancellation, not downstream completion.

The optional publish-search true setting publishes configured alias names,
not target URIs or payloads. Spotlight can merge them and explicitly query
provider plugin-automate.run-flow work on the current queryProviders host.
The latter requires a separate search-query grant. See SDK README for the
read-only dynamic search result contract.

No general edgez:// endpoint, arbitrary bidirectional command bridge, or
generic request/reply payload protocol is exported.
