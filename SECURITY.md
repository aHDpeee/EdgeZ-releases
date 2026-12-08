# Security

## Report a vulnerability privately

Use [Report a vulnerability](https://github.com/aHDpeee/EdgeZ-releases/security/advisories/new) in GitHub's private vulnerability reporting interface. Do not publish exploit details, private device data, tokens, signing keys or full configuration dumps in public issues.

Include affected engine and plugin versions, Android version, the relevant permission or trust boundary, reproducible steps with synthetic data, and expected versus actual behavior. A maintainer can ask for more information through the private report.

## Preview status

The latest published engine and matching SDK are development previews, not certified production releases. Security fixes are prioritized for the current supported preview; there is no promised response deadline or long-term support guarantee.

## Safe use

Obtain the APK from the official release page, verify published checksums, and update without uninstalling an existing matching-signature installation. Review each plugin's requested access and approve only what it needs. Keep native navigation and recovery options available. Revoke permissions or disable a plugin if necessary.

Checksum validation is not a substitute for publisher trust, code review, or a full security audit. Android/OEM limitations and physical device acceptance remain relevant.

## Published APK scan

[EdgeZ v0.1.16 VirusTotal report](https://www.virustotal.com/gui/file/8be2d4f9213bd36cec727f4fce41432fc096d395976618c1dd51676165152eb5/detection) — 0/65 detections, independently retrieved via the API (analysis 2026-12-08 12:15 UTC). Two engines timed out and six could not process the file type. The SHA-256 matches the published release asset: `8be2d4f9213bd36cec727f4fce41432fc096d395976618c1dd51676165152eb5`. This scan does not establish that the APK is free of vulnerabilities or malicious behavior. New APKs require separate verification.

[Latest engine release scan report](https://github.com/aHDpeee/EdgeZ-releases/releases/latest/download/virustotal-report.json). Automatic verification is part of the private release workflow; its public output is bound to the exact APK SHA-256. A missing or failed report is not evidence of safety.
