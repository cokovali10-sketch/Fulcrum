---
name: token-efficiency
description: Minimize LLM token usage using AST skeletonization, symbol indexing, and compact diffs.
category: memory
tags: tokens, skeleton, diff, compression
---
# Token Efficiency Skill
1. Use `skeletonize_python()` or `fulcrum index` before reading large files.
2. Inspect `compact_diff()` instead of re-reading entire modified files.
