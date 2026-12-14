---
name: obsidian-notes
description: Draft, summarize, or update Obsidian Markdown notes while preserving YAML properties, wiki links, and references.
metadata:
  opencode/autoinvoke: false
---

For drafts, return Markdown in the conversation. When asked to save, use the specified path or check for related notes to avoid duplicates. If several files share the same name and the target is unclear, ask before overwriting one.

- Read the target first. Preserve YAML properties, aliases, tags, block IDs, links, checkbox states, and unrelated sections.
- Lead with the key takeaway. Use `- [ ]` for concrete actions and mark them complete only with evidence.
- Verify new `[[wiki links]]` and `![[attachments]]`. Disambiguate duplicate names with vault-relative paths. Use Markdown links for web sources.
- After saving, reread the changed section and report the path. Leave unrelated notes and `.obsidian` settings untouched.
