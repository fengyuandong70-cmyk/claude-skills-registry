# Contributing to claude-skills-registry

## Adding a new skill

1. Fork this repository
2. Add your skill as `skills/<name>/<version>/SKILL.md`
3. Ensure SKILL.md has valid YAML frontmatter with `name` and `description`
4. Run `python scripts/build-index.py` to regenerate index.json
5. Submit a PR

## Requirements

- `name` must be lowercase, hyphen-separated (e.g., `my-skill`)
- `description` must be clear and trigger-appropriate (max 1024 chars)
- Each skill version gets its own directory (semver)

## License

By contributing, you agree that your skill is licensed under MIT-0 (no attribution required).
