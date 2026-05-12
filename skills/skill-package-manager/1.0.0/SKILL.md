---
name: skill-package-manager
description: Install, update, remove, list, and search Claude Code skills from the community registry. Use when user says "install skill X", "remove skill X", "list skills", "search skills", "update skills", "skill registry", "技能安装", "安装技能", "卸载技能", "技能管理".
version: 1.0.0
metadata: {"triggers": ["install skill", "remove skill", "uninstall skill", "delete skill", "update skill", "upgrade skill", "list skills", "search skills", "skill info", "skill registry", "available skills", "安装技能", "卸载技能", "技能管理", "技能列表", "搜索技能"]}
    - "技能列表"
    - "搜索技能"
allowed-tools:
  - Bash
  - Write
  - Read
  - Glob
  - Grep
  - Edit
---

# Skill Package Manager

Manages Claude Code skills from a community registry. Supports install, update, remove, list, and search.

## Registry Configuration

Default registry URL (change to your own fork if needed):
```
REGISTRY_OWNER="claude-skills-community"
REGISTRY_REPO="claude-skills-registry"
REGISTRY_BRANCH="main"
REGISTRY_BASE="https://raw.githubusercontent.com/${REGISTRY_OWNER}/${REGISTRY_REPO}/${REGISTRY_BRANCH}"
REGISTRY_INDEX="${REGISTRY_BASE}/index.json"
```

User can override with: `use registry <owner>/<repo>` or `use registry <full-url>`

## Skill Directory

All skills are installed to `.claude/skills/<name>/`. This directory is auto-discovered by Claude Code.

---

## Command Reference

### `install skill <name>[@version]`
Install a skill from the registry. If no version specified, installs the latest.

Examples:
- `install skill bib-filler` — latest version
- `install skill bib-filler@1.0.0` — specific version
- `install skill ./path/to/file.skill` — local .skill file

### `remove skill <name>`
Uninstall a skill.

### `update skill <name>` / `update all skills`
Check for newer versions and upgrade.

### `list skills`
Show all available skills in the registry.

### `search skills <keyword>`
Search registry skills by name, description, or trigger keywords.

### `skill info <name>`
Show detailed info about a skill (version, description, author, license).

---

## Installation Procedure

Follow these steps when the user says "install skill <name>[@version]":

### Step 1: Parse the request
- Extract skill name (part before `@`)
- Extract version (part after `@`, or "latest" if absent)
- If the argument looks like a file path (contains `/` or `.skill`), handle as local .skill file instead

### Step 2: Fetch registry index
```
curl -sL "${REGISTRY_INDEX}"
```
- If curl fails (network error, DNS, timeout), report the error and suggest checking internet connectivity
- If the response is empty or not valid JSON, report registry unreachable

### Step 3: Find the skill
- Parse the JSON and find entry where `name` matches requested skill name
- If not found:
  - Extract close matches by checking name similarity
  - Show up to 10 similar skills with their display names
  - Report "Skill 'X' not found. Did you mean one of these?" and stop

### Step 4: Determine version
- If "latest": use the entry's `latest` field
- If specific version: verify it exists in entry's `versions` array
  - If not found: show available versions and stop

### Step 5: Check local installation
Check if `.claude/skills/<name>/` exists:
- **Same version installed**: ask "X vY is already installed. Reinstall? [y/N]". If no, skip.
- **Different version installed**: report both versions. Ask "Upgrade from vOld to vNew? [y/N]".
- **Not installed**: proceed.

### Step 6: Download files
Get the file list from index entry's `files` array (or the API):
```
SKILL_DIR="${REGISTRY_BASE}/skills/<name>/<version>/"
```

For each file in the list:
1. Fetch: `curl -sL "${SKILL_DIR}${file}"`
2. If fetch fails for the first file (SKILL.md), abort with clear error
3. If fetch fails for a non-critical file, warn but continue
4. Create parent directories with `mkdir -p`

### Step 7: Write files
For each downloaded file, create it under `.claude/skills/<name>/`:
- Use the Write tool (user will need to grant permission)
- Preserve the directory structure from the registry

### Step 8: Verify installation
After writing all files, verify:
1. `.claude/skills/<name>/SKILL.md` exists
2. SKILL.md has valid YAML frontmatter (starts with `---`)
3. The `name` field matches the installed skill
4. If `_meta.json` exists in registry, confirm it was written

### Step 9: Report
Report to the user:
- Success: "Installed <name> v<version> to .claude/skills/<name>/"
- The skill will be available on next Claude Code session (or now if already in current context)
- Brief description of what the skill does

---

## Removal Procedure

When user says "remove skill <name>":

1. Check `.claude/skills/<name>/` exists
2. If not found, check if directory exists under a slightly different name (version suffix etc.)
3. List the files that will be deleted
4. Confirm with user: "Remove <name> and all associated files? [y/N]"
5. If confirmed: `rm -rf ".claude/skills/<name>/"`
6. Report: "Removed <name>"

---

## Update Procedure

### Update single skill: `update skill <name>`
1. Check current installed version from `.claude/skills/<name>/SKILL.md` frontmatter
2. Fetch registry index
3. Find the skill, get latest version
4. Compare versions:
   - Installed == latest: "Already up to date"
   - Installed < latest: "Upgrade from vOld to vNew? [y/N]"
   - Installed > latest: "Local version vOld is newer than registry vNew. Downgrade? [y/N]"
5. If confirmed, proceed with installation steps 6-9

### Update all skills: `update all skills`
1. List all installed skills in `.claude/skills/*/`
2. For each, check registry for newer version
3. Show summary of upgradable skills
4. Ask: "Upgrade all? [y/N]" or let user pick individually
5. Proceed with upgrades

---

## Listing Skills

When user says "list skills":

1. Fetch registry index
2. Display a formatted table:
   - Name, Latest Version, Description (truncated to 60 chars)
3. Show total count
4. Note which skills are currently installed locally (check `.claude/skills/`)

---

## Searching Skills

When user says "search skills <keyword>":

1. Fetch registry index
2. Filter skills where keyword matches (case-insensitive):
   - name
   - display_name
   - description
   - triggers (from metadata)
3. Display matching results with relevance indication
4. Show total matches
5. If no results, suggest trying different keywords

---

## Viewing Skill Info

When user says "skill info <name>":

1. Fetch registry index
2. Find the skill
3. Display:
   - Name
   - Display name
   - Description (full)
   - Latest version
   - All available versions
   - Author
   - License
   - Triggers/keywords
   - Installed status and version (if installed locally)

---

## Local .skill File Installation

If user provides a path to a `.skill` file (ZIP archive):

1. Verify the file exists
2. Use Python's zipfile module to inspect: `python3 -c "import zipfile; print([n for n in zipfile.ZipFile('path').namelist()])"`
3. Verify `SKILL.md` is in the archive
4. Extract the name from SKILL.md frontmatter
5. Create target directory `.claude/skills/<name>/`
6. Extract all files: `python3 -c "import zipfile; zipfile.ZipFile('path').extractall('target')"`
7. Verify and report

---

## Error Handling

| Error | Response |
|---|---|
| Network failure | Report connectivity issue. Suggest retrying later. |
| Skill not found | Show 10 closest matches from registry |
| Version not found | Show available versions for that skill |
| Install dir unwritable | Suggest granting permission when prompted |
| Corrupt download | Tell user, suggest retrying |
| No registry configured | Show how to set up the registry URL |
