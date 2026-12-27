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


def notes(beta, sha):
    previous = output("git", "tag", "--merged", f"{sha}^", "--sort=-version:refname")
    start = next((t for t in previous.splitlines() if TAG.fullmatch(t)), None)
    span = f"{start}..{sha}" if start else sha
    changes = output("git", "log", "--first-parent", "--format=- %s (%h)",
                     "--invert-grep", "--grep=^Link v.* in README ", span)
    return (f"{download_line(beta)}\n\n### Changes\n\n{changes}\n\n"
            "Quit PapaPaste, CocoPaste or psst before installing. Open the DMG and drag "
            "PapaPaste into Applications. Press **⇧⌘V** for history or **⇧⌘C** for Paste Stack.\n\n"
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
    files = [str(dmg), str(checksum)]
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
            "--latest=false", "--title", f"PapaPaste {beta} for Mac", "--notes", notes(beta, sha))

    release = json.loads(output("gh", "api", f"{endpoint}/tags/{tag}"))
    assets = {a["name"] for a in release["assets"] if a["state"] == "uploaded" and a["size"] > 0}
    if release["draft"] or not release["prerelease"] or not {dmg.name, checksum.name} <= assets:
        raise RuntimeError("Release is incomplete. Leaving the README unchanged.")

    # A subsequent push owns the next link update. Never overwrite newer work.
    if output("git", "ls-remote", "origin", "refs/heads/main").split()[0] != sha:
        print("main has moved. Leaving the README to the newer run.")
        return
    if updated != path.read_text():
        path.write_text(updated)
        run("git", "-c", "user.name=github-actions[bot]",
            "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com",
            "commit", "-m", f"Link {tag} in README [skip ci]", "--", "README.md")
        run("git", "push", "origin", "HEAD:refs/heads/main")


if __name__ == "__main__":
    if sys.argv[1:] == ["version"]:
        print("beta=" + version())
    elif len(sys.argv) == 3 and sys.argv[1] == "publish":
        publish(sys.argv[2])
    else:
        sys.exit("Usage: beta.py version | publish VERSION")
