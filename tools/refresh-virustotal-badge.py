#!/usr/bin/env python3
"""Regenerate a version-specific badge from the latest public engine release."""
import hashlib
import html
import json
import re
import subprocess
import tempfile
from pathlib import Path

REPO = "aHDpeee/EdgeZ-releases"
OUTPUT = Path(__file__).resolve().parents[1] / "media/virustotal.svg"


def get_release():
    return json.loads(subprocess.check_output(
        ["gh", "api", f"repos/{REPO}/releases/latest"], text=True))


def badge(release):
    tag = release["tag_name"]
    if not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag):
        raise ValueError("Unexpected engine tag")
    assets = {x["name"]: x for x in release["assets"]}
    label = "VirusTotal " + tag
    if "virustotal-report.json" not in assets:
        return label, "not verified", "#9f6b00"
    a = assets["virustotal-report.json"]
    apk = assets["EdgeZ.apk"]
    if not 0 < a["size"] < 100_000:
        raise ValueError("Unexpected report size")
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["gh", "release", "download", tag, "-R", REPO,
                        "-p", "virustotal-report.json", "-D", d], check=True)
        raw = (Path(d) / "virustotal-report.json").read_bytes()
    if "sha256:" + hashlib.sha256(raw).hexdigest() != a["digest"]:
        raise ValueError("Report asset digest mismatch")
    r = json.loads(raw)
    if (r["schemaVersion"] != 1 or "sha256:" + r["sha256"] != apk["digest"]
            or r["size"] != apk["size"]):
        raise ValueError("Report is not bound to APK")
    stats = r["stats"]
    counts = [stats[k] for k in ("malicious", "suspicious", "harmless", "undetected")]
    if any(type(n) is not int or n < 0 for n in counts):
        raise ValueError("Invalid detection counts")
    detected, scanned = sum(counts[:2]), sum(counts)
    if r["detections"] != detected or r["scanned"] != scanned:
        raise ValueError("Inconsistent report counts")
    if detected:
        return label, f"{detected}/{scanned} detections", "#b93434"
    if scanned < 20 or r["status"] != "no-detections":
        return label, "not verified", "#9f6b00"
    return label, f"0/{scanned} detections", "#26803c"


def render(label, message, color):
    l, m = max(120, len(label)*7+12), max(100,len(message)*7+12)
    total = l + m
    title = html.escape(label + ": " + message)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{total}" height="20" role="img" aria-label="{title}">'
            f'<title>{title}</title><rect width="{total}" height="20" rx="3" fill="#555"/>'
            f'<rect x="{l}" width="{m}" height="20" rx="3" fill="{color}"/>'
            f'<g fill="#fff" font-family="Verdana,Arial,sans-serif" font-size="11" text-anchor="middle">'
            f'<text x="{l/2}" y="14">{html.escape(label)}</text>'
            f'<text x="{l+m/2}" y="14">{html.escape(message)}</text></g></svg>\n')


if __name__ == "__main__":
    release = get_release()
    try:
        result = badge(release)
    except (ValueError, KeyError, TypeError, subprocess.CalledProcessError):
        tag = release.get("tag_name", "")
        result = ("VirusTotal " + tag if re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag) else "VirusTotal",
                  "not verified", "#9f6b00")
    OUTPUT.write_text(render(*result))
    print(": ".join(result[:2]))
