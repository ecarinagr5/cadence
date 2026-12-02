# Knowledge base

`knowledge_sample/` holds **placeholders** so the RAG pipeline and its tests run without
my private notes. The real knowledge base lives in `data/knowledge/`, which is
git-ignored.

Tag each file with optional YAML frontmatter:

```yaml
---
language: es            # es | en
audience: devs          # devs | non_technical
pillar: build_in_public # dev_to_ai_engineer | build_in_public | ai_at_work | ai_without_hype
---
```
