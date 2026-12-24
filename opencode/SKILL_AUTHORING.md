# Skill authoring guide

`opencode/skills/` is the canonical source for skills used by both OpenCode
and Antigravity. Write every portable skill so both agents can discover and
load it without conversion.

## Layout

```text
opencode/
├── AGENTS.md                  # advertised/hidden skill index
├── SKILL_AUTHORING.md         # this guide (outside skills/, never a skill)
├── scripts/
│   ├── validate_skills.py
│   └── sync_skills.py
└── skills/
    └── skill-id/
        ├── SKILL.md           # workflow and reference links
        └── references/
            └── topic.md       # optional deep detail, loaded on demand
```

- Keep one flat directory per skill directly under `skills/`.
- Do not put `README.md`, indexes, or loose Markdown files in `skills/`.
  OpenCode treats root-level Markdown files as skills, and Antigravity only
  scans one level deep.
- Use lowercase kebab-case IDs, at most 64 characters, matching the directory
  and frontmatter `name` (`^[a-z0-9]+(?:-[a-z0-9]+)*$`).
- Do not keep `SKILL.md` as a long manual. Keep the main workflow focused;
  move lookup tables, language syntax, and checklists into `references/*.md`.

## Frontmatter

```yaml
---
name: skill-id
description: One or two sentences saying what the skill does and when to use it.
---
```

- `name` and `description` are required. Keep `description` at most 1024
  characters and make the trigger concrete.
- Keep the body under 500 lines and at most 24,000 bytes (Antigravity preload
  budget). Each reference file must stay at most 800 lines and 45 KiB.
- Link every reference from `SKILL.md` using a relative Markdown link such as
  `[chart selection](references/chart-selection.md)`. Links inside a reference
  file resolve relative to that file, so link siblings as `other-topic.md`.
  Do not use absolute paths.
- Portable skills use only `name`, `description`, optional
  `disable-slash-command`, and optional `metadata`. Do not use
  OpenCode-specific top-level frontmatter such as `disable-model-invocation`.
- Hidden OpenCode-only skills use:

  ```yaml
  metadata:
    opencode/autoinvoke: false
  ```

  Antigravity ignores this metadata, and `sync_skills.py` excludes such
  skills from the Antigravity destination automatically. Mark a skill hidden
  only when it is truly OpenCode-only.
- Do not use symlinks inside skill directories. Do not add extra top-level
  entries other than `SKILL.md` and `references/`.

## Content style

- Start with a short "when to use" statement and observable steps. Prefer
  decisions, checklists, and verification commands over background essays.
- State prerequisites and safety limits (secrets, destructive commands, live
  data, external services). Redirect unrelated problem classes to the right
  skill instead of duplicating another skill.
- Keep examples copy-paste safe. Do not invent CLI flags, APIs, or version
  numbers; verify unstable library details through `docs-research` or
  Context7 before writing them down.
- Keep provider-specific workflow differences explicit: for example,
  `browser-check` in OpenCode versus the built-in `/browser` flow in
  Antigravity, or the built-in `generative_ui` for Antigravity widgets.
- Write new content in English unless the user asks otherwise.

## Validation and sync

Validate before committing and before syncing:

```sh
python3 opencode/scripts/validate_skills.py
python3 opencode/scripts/sync_skills.py --dry-run
python3 opencode/scripts/sync_skills.py
```

The validator checks frontmatter, IDs, size limits, changelog-free layout,
relative links, unreferenced references, and hidden metadata. The sync script
writes all skills to `~/.config/opencode/skills` and the portable subset to
`~/.agents/skills`. Antigravity skips OpenCode-only hidden skills and skills
that duplicate built-ins (`grill-me`). The sync destination stores a
`.ai-agent-dotfiles-skills.json` manifest and only replaces or prunes skills
that it manages, leaving unrelated custom skills untouched.

Useful options:

```sh
python3 opencode/scripts/sync_skills.py --target opencode
python3 opencode/scripts/sync_skills.py --target agy --dry-run
python3 opencode/scripts/sync_skills.py --exclude some-skill
```

## Adding a skill checklist

1. Create `opencode/skills/<id>/SKILL.md` and optional `references/*.md`.
2. Add the skill to the advertised list in `opencode/AGENTS.md` unless it is
   intentionally hidden.
3. Run `validate_skills.py`; fix every error.
4. Run `sync_skills.py --dry-run`, then sync both targets.
5. Commit the skill, guide/script changes, and `AGENTS.md` update together.
