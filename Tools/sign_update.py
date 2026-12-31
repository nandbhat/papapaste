"""Sign the exact DMG and Sparkle feed produced by a main build."""
import os
from pathlib import Path
import plistlib
import subprocess
import sys
import xml.etree.ElementTree as ET

from beta import URL, build_number, changelog


def appcast(beta, bundle_id, size, signature, changes):
    feed = ET.Element("rss", version="2.0", attrib={
        "xmlns:sparkle": "http://www.andymatuschak.org/xml-namespaces/sparkle"
    })
    channel = ET.SubElement(feed, "channel")
    ET.SubElement(channel, "title").text = "PapaPaste for Mac"
    ET.SubElement(channel, "sparkle:bundleIdentifier").text = bundle_id
    item = ET.SubElement(channel, "item")
    display = beta.replace("-beta.", " Beta ")
    ET.SubElement(item, "title").text = "PapaPaste " + display
    ET.SubElement(item, "sparkle:version").text = build_number(beta)
    ET.SubElement(item, "sparkle:shortVersionString").text = display
    ET.SubElement(item, "sparkle:minimumSystemVersion").text = "13.0"
    ET.SubElement(item, "description", {"sparkle:format": "plain-text"}).text = "\n".join(
        "• " + change for change in changes)
    ET.SubElement(item, "enclosure", {
        "url": f"{URL}/download/v{beta}/PapaPaste-{beta}-arm64.dmg",
        "length": str(size), "type": "application/octet-stream", "sparkle:edSignature": signature,
    })
    ET.indent(feed)
    return ET.tostring(feed, encoding="utf-8", xml_declaration=True) + b"\n"


def sign(beta):
    key = os.environ.pop("SPARKLE_PRIVATE_KEY", "").strip()
    if not key:
        raise RuntimeError("Missing Sparkle signing secret")
    build = Path(".build")
    tool, = build.glob("artifacts/*/Sparkle/bin/sign_update")
    dmg = build / f"PapaPaste-{beta}-arm64.dmg"
    feed = build / "appcast.xml"
    info = plistlib.loads((build / "PapaPaste.app/Contents/Info.plist").read_bytes())
    if info["CFBundleVersion"] != build_number(beta) or info["CFBundleShortVersionString"] != beta.split("-")[0]:
        raise RuntimeError("Mismatched build and feed versions")

    def sparkle(*args):
        return subprocess.check_output([tool, "--ed-key-file", "-", *args],
                                       input=key + "\n", text=True).strip()

    signature = sparkle("-p", dmg)
    # Verify against the key embedded in the app, including after a secret change.
    subprocess.run(["swift", "Tools/VerifyUpdate.swift", info["SUPublicEDKey"], signature, dmg], check=True)
    changes = changelog(Path("CHANGELOG.md").read_text(), beta)[0]["changes"]
    feed.write_bytes(appcast(beta, info["CFBundleIdentifier"], dmg.stat().st_size, signature, changes))
    sparkle(feed)
    sparkle("--verify", feed)


if __name__ == "__main__":
    sign(sys.argv[1])
