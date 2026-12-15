# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository purpose

This is the GitHub profile repository, not an application. `README.md` is the public profile content; `LICENSE` holds the license. There is no package manifest or build step.

## Editing and checks

- Preserve the author's voice and existing introduction. Do not invent biographical facts, employment details, or project claims.
- Project links must point to public repositories. Never add private repository names or links to the profile.
- Run `git diff --check` and inspect `git diff -- README.md CLAUDE.md` before proposing a change.
- Run the offline suite from the repository root:

  ```sh
  python3 -B -m unittest discover -s tests -v
  ```

  The standard-library suite checks only `README.md`, `CLAUDE.md`, and `LICENSE` for nonempty UTF-8 text, final newlines, and trailing whitespace. It checks local Markdown link paths and the HTTPS GitHub owner/repository shape of project URLs. Negative fixtures test the checker. It makes no network requests and cannot establish repository existence or public visibility; heading anchors and full Markdown syntax are not validated.
- `.github/workflows/ci.yml` runs this command on pushes, pull requests, and manual dispatch with Ubuntu and Python 3.12. It uses read-only repository permissions and installs no test dependencies.
- Separately verify public link targets and preview Markdown on GitHub when changing profile links. The offline suite does not replace those checks.
