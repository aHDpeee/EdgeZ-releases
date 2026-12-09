# EdgeZ coding-agent guide

This public repository distributes EdgeZ and its standalone plugin SDK. Android
engine source, private release tooling, and signing keys are not part of this
checkout. Build the user's idea as a plugin without modifying the APK.

1. Read [Agent quickstart](sdk/agents.md), then the relevant primary SDK
   references linked there. Use [the types](sdk/types/edgez.d.ts) and
   [manifest schema](sdk/manifest.schema.json) to check signatures and fields.
2. Start from the smallest working JS template. Keep the plugin project
   separate from this distribution repository unless asked to contribute a
   public example or documentation here.
3. Describe an explicit user action, what data it uses, and the minimum
   permissions. Use only APIs and feature flags documented for the target
   EdgeZ version. Do not invent capabilities, modify host permissions, or
   bundle another person's data, secrets, or code without authorization.
4. Package and validate the final `.edgez`. Report the artifact, SHA-256,
   requested capabilities, and what was checked. CLI validation does not
   execute the plugin; device import, approval, activation, and runtime tests
   are separate. Do not publish or operate a device unless the user asked.
5. For public SDK or docs changes, run the relevant checks in
   [Developing](sdk/developing.md). Keep links and examples aligned with the
   shipped contract. See [SDK licensing](sdk/NOTICE.md) and
   [Security reporting](SECURITY.md).
