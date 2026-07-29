# Skill Build

This directory is the default workspace for newly generated skills in the `skill-v1` flow.

Each generated skill should live in its own self-named folder:

```text
skill-build/
└── my-skill-name/
    ├── SKILL.md
    ├── agents/
    ├── scripts/
    ├── references/
    └── assets/
```

## Default Creation Command

Run from the repository root:

```bash
python3 skill-v1/skill-creator-pro/scripts/init_skill_pro.py \
  my-skill-name \
  --paradigm operator
```

When `--path` is omitted, `init_skill_pro.py` writes to:

```text
skill-v1/skill-build/
```

You can still override the destination with `--path <parent-dir>` when you intentionally want a different location.

## Flow

```text
1. Create or upgrade a skill with skill-creator-pro.
2. Store the candidate under skill-build/<skill-name>/.
3. Review it with skill-creator-pro/scripts/review_skill.py.
4. Evaluate it with skill-benchmark scripts.
5. Use standalone_agent.py for recognition and routing tests.
```

## Rules

- Use lowercase hyphen-case folder names.
- Keep one skill per folder.
- Do not put benchmark outputs directly in a skill folder unless they belong to that skill.
- Do not place Python caches, temporary downloads, or one-off reports here.
