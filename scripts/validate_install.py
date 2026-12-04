"""Validate the A.R.C.H Instructions HQ installation using only Python's standard library."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "SOURCE-MANIFEST.json"
INSTRUCTIONS_PATH = ROOT / "projects/a-r-c-h/v0.0.1/CHATGPT_PROJECT_INSTRUCTIONS.md"
LIMIT = 8000

REQUIRED_MARKERS = (
    "BNAI Layers 1–3 only",
    "Repository Branch Library",
    "Workspace Branch Coordination",
    "HEAD → WORKER → VALIDATE → INTERNAL AUDITOR → HEAD",
    "GitHub-hosted public runners",
    "Never use A.R.C.H to delete branches.",
    "I retain final ownership and decision-making authority.",
)


def git_blob_sha1(data: bytes) -> str:
    header = b"blob " + str(len(data)).encode("ascii") + b"\0"
    return hashlib.sha1(header + data).hexdigest()


def validate_instruction_text(text: str) -> int:
    count = len(text)
    if count > LIMIT:
        raise ValueError(f"Project instructions exceed {LIMIT} characters: {count}")
    missing = [marker for marker in REQUIRED_MARKERS if marker not in text]
    if missing:
        raise ValueError("Missing required instruction markers: " + ", ".join(missing))
    headings = [f"## {number}." for number in range(1, 9)]
    missing_headings = [heading for heading in headings if heading not in text]
    if missing_headings:
        raise ValueError("Missing required sections: " + ", ".join(missing_headings))
    if "Blender-Agent Refinement Toolkit" in text or "Archivewright" in text:
        raise ValueError("BART-specific sample identity leaked into the A.R.C.H profile")
    return count


def validate_source_archive() -> int:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    upstream = manifest["upstream"]
    entries = upstream["files"]
    if upstream["file_count"] != 23 or len(entries) != 23:
        raise ValueError("Expected exactly 23 pinned upstream source files")
    installed_paths = [entry["installed_path"] for entry in entries]
    if len(set(installed_paths)) != len(installed_paths):
        raise ValueError("Duplicate upstream source paths")
    for entry in entries:
        path = ROOT / entry["installed_path"]
        if not path.is_file():
            raise ValueError(f"Missing upstream file: {entry['installed_path']}")
        actual = git_blob_sha1(path.read_bytes())
        if actual != entry["blob_sha1"]:
            raise ValueError(f"Upstream source differs from pinned blob: {entry['installed_path']}")
    return len(entries)


def validate_profile() -> int:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    profile = manifest["local_profile"]
    if profile["project"] != "A.R.C.H" or profile["version"] != "v0.0.1":
        raise ValueError("Unexpected active A.R.C.H instruction profile")
    text = INSTRUCTIONS_PATH.read_text(encoding="utf-8")
    count = validate_instruction_text(text)
    if count != profile["character_count"]:
        raise ValueError(f"Character count differs from manifest: {count} != {profile['character_count']}")
    if profile["character_limit"] != LIMIT:
        raise ValueError("Manifest character limit differs from validator limit")
    required_files = (
        "projects/a-r-c-h/v0.0.1/README.md",
        "projects/a-r-c-h/v0.0.1/ACCEPTANCE.md",
        "projects/a-r-c-h/v0.0.1/VERIFICATION.md",
        "AGENTS.md",
        ".github/workflows/instructions-hq-validation.yml",
        "graphify/README.md",
        "graphify/versions.json",
        "graphify/versions.mmd",
    )
    for relative in required_files:
        if not (ROOT / relative).is_file():
            raise ValueError(f"Missing installation document: {relative}")
    lineage = json.loads((ROOT / "graphify/versions.json").read_text(encoding="utf-8"))
    if lineage["graph"]["mcp_verified"] is not False:
        raise ValueError("Manual lineage must not claim Graphify MCP verification")
    if lineage["graph"]["active_version"] != "v0.0.1":
        raise ValueError("Lineage active version differs from local profile")
    return count


def main() -> None:
    source_count = validate_source_archive()
    character_count = validate_profile()
    print("UPSTREAM_SOURCE_INTEGRITY=PASS")
    print(f"UPSTREAM_FILES_VERIFIED={source_count}")
    print("ARCH_PROJECT_INSTRUCTIONS=PASS")
    print(f"PROJECT_INSTRUCTION_CHARACTERS={character_count}/{LIMIT}")
    print("MANUAL_GRAPHIFY_PROVENANCE=PASS (MCP not claimed)")


if __name__ == "__main__":
    main()
