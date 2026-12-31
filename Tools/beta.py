"""Select and publish PapaPaste betas. Run from the repository root."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

REPO = "nandbhat/papapaste"
URL = f"https://github.com/{REPO}/releases"
TAG = re.compile(r"v(\d+\.\d+\.\d+)-beta\.([1-9]\d*)")


def output(*args):
    return subprocess.check_output(args, text=True).strip()


def run(*args):
    subprocess.run(args, check=True)


def choose_version(base, tags, on_commit):
    if not re.fullmatch(r"\d+\.\d+\.\d+", base):
        raise ValueError("VERSION must contain a three-part version")
    numbers = []
    for tag in tags:
        match = TAG.fullmatch(tag)
        if match and match[1] == base:
            if tag in on_commit:
                return tag[1:]  # A re-run must use the original beta.
            numbers.append(int(match[2]))
    if f"v{base}" in tags:
        raise ValueError("This version is already stable. Bump VERSION before releasing.")
    return f"{base}-beta.{max(numbers, default=0) + 1}"


def version():
    return choose_version(Path("VERSION").read_text().strip(),
                          output("git", "tag").splitlines(),
                          output("git", "tag", "--points-at", "HEAD").splitlines())


def build_number(beta):
    # Keep Sparkle's comparison numeric when the beta counter resets.
    base, number = TAG.fullmatch("v" + beta).groups()
    major, minor, patch = map(int, base.split("."))
    if max(major, minor, patch, int(number)) > 99:
        raise ValueError("Build version components must fit in two digits")
    return f"{100 * major + minor}.{patch}.{number}"


def download_line(beta):
    number = TAG.fullmatch("v" + beta)[2]
    dmg = f"PapaPaste-{beta}-arm64.dmg"
    return (f"**[Download for Mac]({URL}/download/v{beta}/{dmg})** · Apple silicon · macOS 13+ · "
            f"[Beta {number} release notes]({URL}/tag/v{beta})")


def readme(text, beta):
    updated, count = re.subn(r"^\*\*\[Download for Mac\].*$", download_line(beta), text, flags=re.M)
    if count != 1:
        raise ValueError("Expected exactly one README download line")
    return updated


def changelog(text, beta=None):
    """Read the same plain-language entries for the app and GitHub."""
    entries = {}
    current = None
    for line in text.splitlines():
        if not line.strip() or line.startswith("# "):
            continue
        if line.startswith("## "):
            current = line[3:].strip()
            if not TAG.fullmatch("v" + current) or current in entries:
                raise ValueError(f"Invalid or duplicate changelog version: {current}")
            entries[current] = []
        elif current and line.startswith("- ") and line[2:].strip():
            entries[current].append(line[2:].strip())
        else:
            raise ValueError(f"Expected a version or bullet in CHANGELOG.md: {line}")
    if not entries or not all(entries.values()):
        raise ValueError("Each changelog version needs a note")

    def key(version):
        base, number = TAG.fullmatch("v" + version).groups()
        return tuple(map(int, base.split(".") + [number]))

    if beta:
        entries.setdefault(beta, ["No changes were listed for this update."])
    return [{"version": v.split("-")[0], "beta": key(v)[-1], "changes": entries[v]}
            for v in sorted(entries, key=key, reverse=True) if not beta or key(v) <= key(beta)]


def notes(beta):
    current = changelog(Path("CHANGELOG.md").read_text(), beta)[0]
    changes = "\n".join("- " + line for line in current["changes"])
    dmg = f"PapaPaste-{beta}-arm64.dmg"
    return (f"### What’s new in Beta {current['beta']}\n\n{changes}\n\n"
            f"**[Download for Mac]({URL}/download/v{beta}/{dmg})** · Apple silicon · macOS 13+\n\n"
            "From Beta 6 onward, choose **Check for Updates…** in the PapaPaste menu. "
            "For your first install or an upgrade from an earlier beta, quit the old copy, "
            "open the DMG and drag PapaPaste into Applications. "
            "Open PapaPaste and press **⇧⌘V** to see your clipboard history.\n\n"
            "This beta is ad hoc signed and has no Apple notarization. "
            "The attached SHA-256 file lets you verify the download.")


def publish(beta):
    sha = os.environ["GITHUB_SHA"]
    if (os.environ["GITHUB_REPOSITORY"] != REPO or os.environ["GITHUB_REF"] != "refs/heads/main"
            or os.environ["GITHUB_EVENT_NAME"] != "push" or output("git", "rev-parse", "HEAD") != sha):
        raise RuntimeError("Only a checked main push can publish")
    if beta != version():
        raise RuntimeError("Beta tags changed since packaging. Re-run the full workflow.")
    tag = "v" + beta
    dmg = Path(".build") / f"PapaPaste-{beta}-arm64.dmg"
    checksum = dmg.with_suffix(".dmg.sha256")
    digest = hashlib.sha256(dmg.read_bytes()).hexdigest()
    if checksum.read_text().strip() != f"{digest}  {dmg.name}":
        raise RuntimeError("Beta checksum mismatch")

    path = Path("README.md")
    updated = readme(path.read_text(), beta)
    endpoint = f"repos/{REPO}/releases"
    releases = json.loads(output("gh", "api", endpoint + "?per_page=100"))
    existing = next((r for r in releases if r["tag_name"] == tag), None)
    tagged = tag in output("git", "tag", "--points-at", "HEAD").splitlines()
    feed = Path(".build/appcast.xml")
    files = [str(dmg), str(checksum), str(feed)]
    if existing and existing["draft"]:
        if existing["target_commitish"] != sha or not existing["prerelease"]:
            raise RuntimeError("Refusing to change an unrelated draft")
        run("gh", "release", "upload", tag, *files, "--clobber")
        run("gh", "release", "edit", tag, "--draft=false", "--prerelease", "--latest=false")
    elif existing:
        if not tagged or not existing["prerelease"]:
            raise RuntimeError("Refusing to change an unrelated release")
        print(f"{tag} is already published")
    elif tagged:
        raise RuntimeError("Tag already exists without a corresponding prerelease")
    else:
        run("gh", "release", "create", tag, *files, "--target", sha, "--prerelease",
            "--latest=false", "--title", f"PapaPaste {beta} for Mac", "--notes", notes(beta))

    release = json.loads(output("gh", "api", f"{endpoint}/tags/{tag}"))
    assets = {a["name"]: a["digest"] for a in release["assets"] if a["state"] == "uploaded" and a["size"] > 0}
    if release["draft"] or not release["prerelease"] or not {dmg.name, checksum.name, feed.name} <= assets.keys():
        raise RuntimeError("Release is incomplete. Leaving the feed and README unchanged.")
    # Rebuilding the same commit produces a different DMG. Always keep the original
    # signed feed and installer paired if a previous publish stopped after upload.
    if existing and not existing["draft"]:
        run("gh", "release", "download", tag, "--pattern", feed.name, "--output", str(feed), "--clobber")
    elif assets[dmg.name] != "sha256:" + digest:
        raise RuntimeError("Uploaded installer digest mismatch")
    if assets[feed.name] != "sha256:" + hashlib.sha256(feed.read_bytes()).hexdigest():
        raise RuntimeError("Uploaded feed digest mismatch")

    # A subsequent push owns the next link update. Never overwrite newer work.
    if output("git", "ls-remote", "origin", "refs/heads/main").split()[0] != sha:
        print("main has moved. Leaving the README to the newer run.")
        return
    published = Path("appcast.xml")
    if updated != path.read_text() or not published.exists() or published.read_bytes() != feed.read_bytes():
        path.write_text(updated)
        published.write_bytes(feed.read_bytes())
        run("git", "add", "--", "README.md", "appcast.xml")
        run("git", "-c", "user.name=github-actions[bot]",
            "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com",
            "commit", "-m", f"Publish {tag} in appcast and README [skip ci]", "--", "README.md", "appcast.xml")
        run("git", "push", "origin", "HEAD:refs/heads/main")


if __name__ == "__main__":
    if sys.argv[1:] == ["version"]:
        print("beta=" + version())
    elif sys.argv[1:] == ["changelog"]:
        number = os.environ.get("PAPAPASTE_BUILD_NUMBER")
        beta = Path("VERSION").read_text().strip() + "-beta." + number if number else None
        print(json.dumps(changelog(Path("CHANGELOG.md").read_text(), beta)))
    elif len(sys.argv) == 3 and sys.argv[1] == "build-number":
        print(build_number(Path("VERSION").read_text().strip() + "-beta." + sys.argv[2]))
    elif len(sys.argv) == 3 and sys.argv[1] == "publish":
        publish(sys.argv[2])
    else:
        sys.exit("Usage: beta.py version | changelog | build-number N | publish VERSION")
