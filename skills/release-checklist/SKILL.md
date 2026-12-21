---
name: release-checklist
description: Pre-release verification: tests, packaging, clean git status, and documentation sync.
category: devops
tags: release, packaging, verification, git
---
# Release Checklist Skill
1. Run the full test suite and verify zero failures.
2. Build and install the package cleanly (`pip install --no-build-isolation .`).
3. Verify `README.md` and `CHANGELOG` match actual implemented behavior.
