---
name: start-work
description: Start any piece of work from a short description. Classifies it as feat/fix/chore, branches from latest main, runs the right superpowers skill (brainstorming for features, systematic-debugging for bugs), implements, verifies, and opens a PR to main. Use as /start-work <short description>.
argument-hint: <short description of the feature, bug or chore>
---

# start-work

The user gives a short description: `$ARGUMENTS`. Follow these steps in order.

## 1. Classify

Pick one type from the description:

- **feat**: new behavior or capability (e.g. "add BM25 search")
- **fix**: something is broken, a bug, a failing test, unexpected behavior
- **chore**: tooling, deps, config, docs, refactor, cleanup with no behavior change

If it is genuinely ambiguous, ask one short question. Otherwise decide and state the choice in one line.

## 2. Branch from latest main

1. `git status --short`. If the tree is dirty, stop and ask the user what to do with the changes (commit, stash, or discard). Never discard on your own.
2. `git fetch origin`
3. `git switch -c <type>/<kebab-slug> origin/main`
   - Slug: 2 to 5 lowercase words from the description, e.g. `feat/hybrid-search-rrf`, `fix/chunk-overlap-off-by-one`, `chore/add-eval-folder`.
   - If the branch name already exists, ask before reusing it.

## 3. Work, by type

- **feat / chore with design choices**: invoke `superpowers:brainstorming` first (the user will be asked questions; wait for the answers). Write the agreed spec to `docs/specs/<slug>.md`. Then invoke `superpowers:writing-plans` and write the plan to `docs/plans/<slug>.md`. Commit both on the branch before any implementation code (`docs: add spec and plan for <slug>`).
- **fix**: invoke `superpowers:systematic-debugging` to find the root cause before changing anything. Write a failing test that reproduces the bug, then fix it. Put the root cause in the PR body.
- **small chore** (config, docs, rename): skip brainstorming, just do it.

### TDD (feat and fix)

Follow `superpowers:test-driven-development` strictly: write one failing test, run it and see it fail for the right reason, write the minimal code to pass, run it and see it pass, then refactor. Put tests in the matching folder (`tests/` for backend and ingest, `eval/` for evaluation data, `widget/` tests for the React widget). If something is not practically testable (a Colab notebook, a prompt wording tweak), say so explicitly in the PR instead of skipping silently.

Project rules from CLAUDE.md always apply: plain Python functions (no LangChain), answers only from retrieved chunks, keys only in `.env`, Colab for Whisper, 8 GB RAM / no GPU.

## 4. Verify

Invoke `superpowers:verification-before-completion`. Run the tests and, for widget changes, `npm run build` in `widget/`. Do not claim success without showing the command output. If something fails, say so and fix it before continuing.

## 5. Review and update docs (when the work is finished)

Do this before committing the final changes, and only once:

1. **Code review:** if a review has not already been done on this branch, invoke `superpowers:requesting-code-review` on the diff against `origin/main`. Fix real findings (use `superpowers:receiving-code-review`: verify each one, do not blindly accept), re-run the tests, and note in the PR what was fixed or skipped and why.
2. **Update docs that changed:** check each of these against what was actually built and edit only what is now out of date:
   - `README.md`: setup, run commands, layout, status
   - `CLAUDE.md`: stack, pipeline, layout, and the "Current status / Next" line
   - the `CLAUDE.md` inside every folder the branch touched (`ingest/`, `backend/`, `widget/`, `eval/`, `data/`): layout, rules, and "Current state". If a new top-level folder was added, create its `CLAUDE.md` too
   - `docs/specs/<slug>.md` and `docs/plans/<slug>.md`: record decisions or scope that changed during implementation, and mark finished plan steps
   If nothing is stale, leave the files alone and say so. Commit doc updates as `docs: ...`.

## 6. Commit, push, open the PR

1. Commit in small logical commits with conventional messages (`feat: ...`, `fix: ...`, `chore: ...`). End each with the attribution line given in the session reminder.
2. `git push -u origin <branch>`
3. `gh pr create --base main --head <branch> --title "<type>: <summary>" --body "<what, why, how tested>"`. End the PR body with the attribution line given in the session reminder.
   - If `gh` is not on PATH in this shell, use `& "C:\Program Files\GitHub CLI\gh.exe"`.
4. Bind and check the PR with the ccd_pr tools (`get_status`, `bind_pr` if needed). Do not poll CI yourself.
5. Report the PR link, what was done, what was verified, and anything not done.

## Hard rules

- Never commit to `main` directly. Never force-push. Never merge the PR; the user does that.
- Never commit `.env`, `data/audio`, `data/chroma`, `.venv` or `node_modules`.
- Stop and ask if the work turns out to be much larger than the description suggested; propose splitting it into several PRs.
