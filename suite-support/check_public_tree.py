"""Inspect the exact tracked demo files before public Git delivery."""

import json
import hashlib
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_BINARY = {".aficons", ".jar", ".der", ".p12", ".pb"}
TRUSTSTORE_PATHS = {f"projects/workspace/qa-truststore.{extension}" for extension in ("jks", "jceks", "p12", "pfx", "bks", "bcfks", "uber")}
MEDIA_PATHS = {f"docs/media/{story}.{extension}"
               for story in ("first-result-3.0.4", "kafka-profiles-3.0.4", "archverity-5.0-route-break")
               for extension in ("mp4", "png")}
HISTORICAL_STILLS_MANIFEST_SHA256 = "fe88ec77e0f81c850c21af527bdfd0449b049961a2dec47bde1f213680d85adc"
CURRENT_MEDIA = "docs/media/7.4.0/"
CURRENT_SIGNATURES = {".png": (0, b"\x89PNG\r\n\x1a\n"), ".gif": (0, b"GIF89a"), ".mp4": (4, b"ftyp")}  # offset, bytes
EXCLUDED = {"node_modules", "build", "work", ".idea", ".gradle", "__pycache__", "SOURCE", "plugin-backend", "plugin-frontend"}


def check_media(relative, data, manifest):
    """Admit only the inspected recordings and their exact poster bytes."""
    if relative not in MEDIA_PATHS or set(manifest["files"]) != MEDIA_PATHS:
        raise ValueError(f"Unreviewed media path: {relative}")
    if len(data) > 2_000_000:
        raise ValueError(f"Unexpected large staged artifact: {relative}")
    expected = manifest["files"][relative]
    if len(data) != expected["bytes"] or hashlib.sha256(data).hexdigest() != expected["sha256"]:
        raise ValueError(f"Unreviewed media bytes: {relative}")


def check_historical_still(relative, data, manifest):
    """Check already-published stills, without adding video or path wildcards."""
    expected = manifest.get("files", {}).get(relative)
    if expected is None:
        raise ValueError(f"Unreviewed historical still path: {relative}")
    suffix = Path(relative).suffix
    signature = b"\x89PNG\r\n\x1a\n" if suffix == ".png" else b"\xff\xd8\xff" if suffix == ".jpg" else None
    if signature is None or not data.startswith(signature) or len(data) > 2_000_000:
        raise ValueError(f"Invalid historical still: {relative}")
    if len(data) != expected["bytes"] or hashlib.sha256(data).hexdigest() != expected["sha256"]:
        raise ValueError(f"Unreviewed historical still bytes: {relative}")


def check_current_media(relative, data, manifest):
    """Admit the reviewed frames and recording of the current version, byte for byte."""
    expected = manifest.get("files", {}).get(relative)
    if expected is None or not relative.startswith(CURRENT_MEDIA):
        raise ValueError(f"Unreviewed current media path: {relative}")
    offset, signature = CURRENT_SIGNATURES.get(Path(relative).suffix, (0, None))
    if signature is None or not data.startswith(signature, offset) or len(data) > 2_000_000:
        raise ValueError(f"Invalid current media: {relative}")
    if len(data) != expected["bytes"] or hashlib.sha256(data).hexdigest() != expected["sha256"]:
        raise ValueError(f"Unreviewed current media bytes: {relative}")


def checked_index_paths(root):
    staged = subprocess.check_output(["git", "ls-files", "--stage", "-z"], cwd=root)
    paths = {}
    for entry in staged.decode("utf-8").split("\0"):
        if not entry:
            continue
        metadata, relative = entry.split("\t", 1)
        mode, _, stage = metadata.split()
        if stage != "0" or mode not in {"100644", "100755"} or relative in paths:
            raise ValueError(f"Non-regular or unmerged Git index entry: {relative}")
        parts = Path(relative).parts
        for count in range(1, len(parts) + 1):
            item = root.joinpath(*parts[:count])
            if item.is_symlink() or getattr(item, "is_junction", lambda: False)():
                raise ValueError(f"Linked working tree path: {relative}")
        paths[relative] = mode
    return paths


def check():
    modes = checked_index_paths(ROOT)
    subprocess.run(["git", "diff", "--quiet", "--exit-code"], cwd=ROOT, check=True)
    paths = list(modes)
    if not paths:
        raise ValueError("Stage the scoped demo tree before inspecting public delivery")
    forbidden = re.compile(r"(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|AKIA[A-Z0-9]{16})")
    truststores = json.loads((ROOT / "suite-support/public_truststores.json").read_text(encoding="utf-8"))
    media = json.loads((ROOT / "suite-support/public_media.json").read_text(encoding="utf-8"))
    historical_bytes = (ROOT / "suite-support/historical_stills.json").read_bytes()
    if hashlib.sha256(historical_bytes).hexdigest() != HISTORICAL_STILLS_MANIFEST_SHA256:
        raise ValueError("Historical still inventory changed; review the update explicitly")
    historical = json.loads(historical_bytes)
    if not set(historical["files"]).issubset(paths):
        raise ValueError("Historical still inventory has missing tracked files")
    if set(media["files"]) != MEDIA_PATHS or not MEDIA_PATHS.issubset(paths):
        raise ValueError("Public recording/poster inventory does not match the reviewed media")
    if set(truststores["files"]) != TRUSTSTORE_PATHS or truststores["certificate_sha256"] != hashlib.sha256((ROOT / "projects/workspace/qa-cert.der").read_bytes()).hexdigest():
        raise ValueError("Public-only truststore inventory does not match the reviewed certificate")
    current = json.loads((ROOT / "suite-support/current_media.json").read_text(encoding="utf-8"))
    if not set(current["files"]).issubset(paths) or not (ROOT / current["runRecord"]).is_file():
        raise ValueError("Current media inventory has missing tracked files or no run record")
    total, binaries = 0, []
    for relative in paths:
        path = Path(relative)
        if relative in TRUSTSTORE_PATHS:
            data = (ROOT / path).read_bytes()
            if hashlib.sha256(data).hexdigest() != truststores["files"][relative]["sha256"]:
                raise ValueError(f"Unreviewed truststore bytes: {relative}")
            total += len(data)
            binaries.append(relative)
            continue
        if set(path.parts) & EXCLUDED or path.suffix in {".key", ".keystore", ".jks", ".pfx", ".class"} or path.name.startswith(".env"):
            raise ValueError(f"Non-demo/private/generated path staged: {relative}")
        data = (ROOT / path).read_bytes()
        total += len(data)
        if len(data) > 2_000_000:
            raise ValueError(f"Unexpected large staged artifact: {relative}")
        if relative.startswith(CURRENT_MEDIA):
            check_current_media(relative, data, current)
            binaries.append(relative)
            continue
        if path.suffix == ".mp4" or relative in MEDIA_PATHS:
            check_media(relative, data, media)
            binaries.append(relative)
            continue
        if path.suffix in {".png", ".jpg", ".jpeg"}:
            if modes[relative] != "100644":
                raise ValueError(f"Unexpected historical still mode: {relative}")
            check_historical_still(relative, data, historical)
            binaries.append(relative)
            continue
        if path.suffix in ALLOWED_BINARY:
            if path.suffix == ".jar" and path.name != "gradle-wrapper.jar":
                raise ValueError(f"Non-wrapper compiled code staged: {relative}")
            binaries.append(relative)
            continue
        text = data.decode("utf-8")
        if forbidden.search(text) or any(("-----BEGIN " + kind + "-----") in text for kind in ("PRIVATE KEY", "RSA PRIVATE KEY", "EC PRIVATE KEY", "OPENSSH PRIVATE KEY", "ENCRYPTED PRIVATE KEY")):
            raise ValueError(f"Credential/private-key marker in staged file: {relative}")
    return {"status": "PUBLIC_TREE_PASS", "files": len(paths), "bytes": total,
            "reviewed_binary_inputs": binaries, "boundary": "Exact tracked demo tree; seven public-only truststores and three inspected native IDEA recordings/posters, the reviewed media of the current version and pinned already-published historical stills"}


if __name__ == "__main__":
    print(json.dumps(check()))
