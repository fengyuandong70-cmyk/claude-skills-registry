#!/usr/bin/env python3
"""Validate a skill submission PR — checks SKILL.md format, name consistency, required fields."""

import json
import os
import re
import sys

SKILLS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "skills")


def parse_frontmatter(text):
    """Extract YAML frontmatter fields."""
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if not m:
        return {}
    result = {}
    for line in m.group(1).splitlines():
        kv = re.match(r'^(\w+)\s*:\s*(.*)', line)
        if kv:
            key = kv.group(1)
            val = kv.group(2).strip().strip('"').strip("'")
            result[key] = val
    return result


def validate():
    errors = []

    if not os.path.isdir(SKILLS_DIR):
        print("No skills/ directory found — nothing to validate.")
        return

    for skill_name in sorted(os.listdir(SKILLS_DIR)):
        skill_path = os.path.join(SKILLS_DIR, skill_name)
        if not os.path.isdir(skill_path) or skill_name.startswith("."):
            continue

        versions = sorted(os.listdir(skill_path))
        if not versions:
            errors.append(f"{skill_name}: no version directories")

        for ver in versions:
            ver_path = os.path.join(skill_path, ver)
            if not os.path.isdir(ver_path):
                continue

            skill_md = os.path.join(ver_path, "SKILL.md")
            if not os.path.isfile(skill_md):
                errors.append(f"{skill_name}/{ver}: missing SKILL.md")
                continue

            with open(skill_md, "r", encoding="utf-8") as f:
                meta = parse_frontmatter(f.read())

            if "name" not in meta:
                errors.append(f"{skill_name}/{ver}: SKILL.md missing 'name' in frontmatter")
            elif meta["name"] != skill_name:
                errors.append(f"{skill_name}/{ver}: frontmatter name '{meta['name']}' != directory name '{skill_name}'")

            if "description" not in meta:
                errors.append(f"{skill_name}/{ver}: SKILL.md missing 'description'")

            # Check for any .skill files in the version directory
            for root, dirs, files in os.walk(ver_path):
                for fn in files:
                    if fn.endswith(".skill"):
                        errors.append(f"{skill_name}/{ver}: .skill files should not be inside the registry")

    if errors:
        print("Validation failed:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)
    else:
        print("All skills validated successfully.")


if __name__ == "__main__":
    validate()
