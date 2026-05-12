# claude-skills-registry

Community skill registry for Claude Code.

## Structure

- `index.json` — Registry manifest (auto-generated, do not edit manually)
- `skills/<name>/<version>/SKILL.md` — Skill definitions
- `scripts/build-index.py` — Regenerate index.json from skills/ tree
- `scripts/validate-submission.py` — CI validation for PRs

## Maintenance

After adding/updating skills, run:
```
python scripts/build-index.py
```

Then commit both the skill files and the updated index.json.
