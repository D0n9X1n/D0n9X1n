# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository purpose

This is the GitHub profile repository, not an application. `README.md` is the public profile content; `LICENSE` holds the license. There is no package manifest, build step, or automated test suite.

## Editing and checks

- Preserve the author's voice and existing introduction. Do not invent biographical facts, employment details, or project claims.
- Project links must point to public repositories. Never add private repository names or links to the profile.
- Run `git diff --check` and inspect `git diff -- README.md CLAUDE.md` before proposing a change.
- Verify link targets and preview Markdown on GitHub; these checks do not require a local server or dependency installation.
