#!/usr/bin/env python3
"""Scan skills/ tree and regenerate index.json with file listings and metadata."""

import json
import os
import re
import sys
from datetime import datetime, timezone

SKILLS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "skills")
INDEX_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "index.json")


def parse_frontmatter(text):
    """Extract YAML frontmatter fields into a flat dict. Handles inline JSON and
    simple multi-line YAML values (lists and nested dicts)."""
    m = re.match(r"^---\s*\n(.*?)\n(?:---|\.\.\.)", text, re.DOTALL)
    if not m:
        return {}

    raw = m.group(1)
    result = {}
    lines = raw.splitlines()
    current_key = None
    current_indent = 0
    # Track multi-line YAML values
    ml_value = None

    for line in lines:
        # Check for a new key-value pair
        kv = re.match(r'^(\w[\w_-]*)\s*:\s*(.*)', line)
        if kv:
            # Save any previous multi-line value
            if current_key and ml_value is not None:
                result[current_key] = ml_value
                ml_value = None

            current_key = kv.group(1)
            val = kv.group(2).strip()

            if val == "" or val == "|":
                # Start of multi-line value
                ml_value = ""
                current_indent = 0  # Will be set by next line
            else:
                result[current_key] = val
                ml_value = None
        elif current_key and ml_value is not None:
            # Continuation of multi-line value
            stripped = line.rstrip()
            # Detect indent level from first content line
            if current_indent == 0 and stripped.strip():
                current_indent = len(stripped) - len(stripped.lstrip())
            # Strip common indent
            if stripped.strip():
                content = stripped[current_indent:] if len(stripped) > current_indent else stripped.lstrip()
                ml_value += content + "\n"
            else:
                ml_value += "\n"

    # Save last multi-line value
    if current_key and ml_value is not None:
        result[current_key] = ml_value.strip()

    # Try parsing metadata as JSON if it looks like JSON
    if "metadata" in result:
        try:
            parsed = json.loads(result["metadata"])
            result["metadata"] = parsed
        except (json.JSONDecodeError, TypeError):
            # Not JSON, keep as string
            pass

    return result


def extract_triggers(meta):
    """Extract trigger list from metadata field."""
    md = meta.get("metadata", {})
    if isinstance(md, dict):
        return md.get("triggers", [])
    if isinstance(md, str):
        try:
            parsed = json.loads(md)
            return parsed.get("triggers", [])
        except (json.JSONDecodeError, TypeError):
            pass
    return []


def collect_files(root):
    """List all files relative to root, excluding __pycache__."""
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d != "__pycache__"]
        for fn in filenames:
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root).replace("\\", "/")
            files.append(rel)
    return sorted(files)


def build_index():
    if not os.path.isdir(SKILLS_DIR):
        print(f"Skills directory not found: {SKILLS_DIR}", file=sys.stderr)
        sys.exit(1)

    skills = []
    for skill_name in sorted(os.listdir(SKILLS_DIR)):
        skill_path = os.path.join(SKILLS_DIR, skill_name)
        if not os.path.isdir(skill_path) or skill_name.startswith("."):
            continue

        versions = sorted(os.listdir(skill_path))
        if not versions:
            continue

        latest_ver = versions[-1]
        skill_ver_path = os.path.join(skill_path, latest_ver)
        skill_md_path = os.path.join(skill_ver_path, "SKILL.md")

        meta = {}
        if os.path.isfile(skill_md_path):
            with open(skill_md_path, "r", encoding="utf-8") as f:
                meta = parse_frontmatter(f.read())

        triggers = extract_triggers(meta)
        md_meta = meta.get("metadata", {})
        if isinstance(md_meta, dict) and md_meta.get("display_name"):
            display_name = md_meta["display_name"]
        else:
            display_name = meta.get("display_name") or meta.get("name", skill_name).replace("-", " ").replace("_", " ").title()

        entry = {
            "name": meta.get("name", skill_name),
            "display_name": display_name,
            "description": meta.get("description", ""),
            "versions": versions,
            "latest": latest_ver,
            "license": meta.get("license", "MIT"),
            "files": collect_files(skill_ver_path),
            "triggers": triggers,
        }
        skills.append(entry)

    index = {
        "$schema": "https://claude-code.dev/schemas/skill-registry.schema.json",
        "registry": "claude-skills-community",
        "description": "Community skill registry for Claude Code.",
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "skills": skills,
    }

    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        json.dump(index, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print(f"Index updated: {len(skills)} skills -> {INDEX_PATH}")


if __name__ == "__main__":
    build_index()
