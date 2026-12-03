# Diocesan Persona Builder - Development History

## Memory Entries
• "Add everything so far to memory" was requested as a memory entry
• Added OpenAI API key
• First run of personas generated
• changes made via Cursor GPT
• major fixes by 0.1% expert
• documentation and push to git

## Exceptions to ~/.claude/CLAUDE.md
- **Python, not TypeScript.** The project began as a Python CLI (initial commit,
  2025-06-12) and has never been ported. Do not port it unasked.
- **pip + venv + requirements.txt, not bun.** Python project; `requirements.txt`
  pins the versions the suite was verified on, `setup.py` carries the lower
  bounds. There is no JS toolchain here.
- The OpenAI key in `.env` belongs to this project. It is unrelated to the
  `ANTHROPIC_API_KEY` / `ANTHROPIC_AUTH_TOKEN` rule: never add either of those
  to this project's environment.
- **Feature work asks before it builds.** The global "for reversible, low-risk
  actions, act rather than ask" yields, for features and behavior changes, to
  superpowers' `brainstorming` gate: ask the design questions and get approval
  before writing code. Reason: the owner chose superpowers as this project's
  development workflow on 2026-12-03. Small fixes, doc edits and config edits
  stay act-first (the skill agrees small changes in chat).

## Development workflow: superpowers
Adopted 2026-12-03 and now the default way work gets done here. Superpowers
(`obra/superpowers`, by Jesse Vincent, MIT) is installed at user scope as
`superpowers@claude-plugins-official`, v7.0.2 when this was written. Its skills
trigger on their own and are mandatory workflows, not suggestions. Where an
instruction in this file or in `~/.claude/CLAUDE.md` conflicts with a skill, the
instruction wins.

**Flow for any feature, behavior change or non-trivial fix** (the plugin
README's "Basic Workflow"):
1. `brainstorming` before building anything. Small changes are agreed in chat; a
   project gets a written design.
2. `using-git-worktrees` after the design is approved.
3. `writing-plans`: tasks of a few minutes, each with exact paths, code and a
   verification step.
4. `subagent-driven-development` or `executing-plans`. The plan handoff asks
   which and recommends one; wait for the owner's answer, never start either on
   your own.
5. `test-driven-development` during implementation: failing test, watch it
   fail, minimal code, watch it pass, commit.
6. `requesting-code-review` between tasks.
7. `finishing-a-development-branch` when the tasks are done.

Also: `systematic-debugging` for any bug or failing test before proposing a fix,
and `verification-before-completion` before saying anything is done, fixed or
passing. If a session goes wrong, ask for `diagnosing-superpowers`.

**Where things go**
- Design specs: `docs/superpowers/specs/YYYY-MM-DD-<topic>-design.md`, committed.
- Plans: `docs/superpowers/plans/YYYY-MM-DD-<feature>.md`, committed.
- Scratch state: `.superpowers/`. Worktrees: `.worktrees/`. Both are gitignored;
  keep worktrees there and nowhere else.
- `.documentation/` is the project's older requirements material. Do not put
  superpowers output there.

**Python and pytest bindings**
- Test command: `venv/bin/python -m pytest`. Baseline on 2026-12-03: 57 passing.
  Confirm the baseline is green before starting a task, and say the current
  count if it has changed.
- The suite is hermetic: no network and no `.env` (the Settings tests pass
  `_env_file=None` and clear `ONET_*`/`OPENAI_*`). Keep new tests that way: mock
  O*NET and OpenAI, never hit a live API from pytest. `test_static.py` runs a
  flake8 undefined-name check as part of the suite.
- TDD here means a failing pytest first, run and seen to fail for the right
  reason, before any production code.
- Worktrees have no `venv/` and no `.env` (both gitignored). Run tests from the
  worktree root with the main checkout's interpreter and the worktree's source:
  `PYTHONPATH=src /Users/chuck/dio-persona-builder/venv/bin/python -m pytest`.
  Verified 2026-12-03: `PYTHONPATH` overrides the editable install, so this tests
  the worktree's code. Do not run `pip install -e .` from a worktree: it would
  repoint the main venv's editable install at that worktree. The installed
  `diocesan-persona-builder` script always runs the main checkout's code.
- Anything that needs credentials (`check_onet_connection.py`, `generate`) runs
  from the main checkout. Ask before copying `.env` into a worktree.

**Guardrails on top of the skills**
- Local commits, as the skills direct, are fine. Never push, force-push, open a
  PR, merge or delete a branch without the owner's explicit go in the current
  conversation. `finishing-a-development-branch` offers merge locally, push and
  PR, keep, or discard: wait for the answer; a discard needs the typed
  confirmation the skill requires.
- "Create a plan" means present it and stop (global rule). `writing-plans` ends
  by asking which execution approach; do not start executing.
- Subagent-driven execution spends tokens in a burst. Use it only when the owner
  picks it at the handoff.
- A live O*NET or OpenAI run costs quota or money. Single-role runs go to a
  scratch directory; a full run needs the owner's go (see Test Commands).
- The brainstorming skill's optional visual companion loads a logo from the
  vendor's site that reports the superpowers version, not project details
  (plugin README, "Visual companion telemetry"; opt out with
  `SUPERPOWERS_DISABLE_TELEMETRY`). Ask before using it.
- The global task-observer session-start protocol still runs first in every
  session; `using-superpowers` loads alongside it.
- Do not edit the plugin's files under `~/.claude/plugins/`.

## Current Status
Live state is in **STATUS.md**. Do not trust a "production ready" claim here: the
June 2025 "expert review" changed code without updating tests, and the
2026-12-03 pass found several bugs it had left (a missing `logger` that crashed
every error handler in `generate`, an education parser that returned nothing for
every role, five retired O*NET codes, disabled TLS verification, credentials
committed to a public repo). Re-verify with the commands below before relying on
any status line.

Where the personas live: the enriched set is Supabase `mpkb2personakbv2.persona_profiles`,
not `output/`. The `output/user/` files are superseded. Do not regenerate over
`output/` without asking.

## Key Architecture Decisions
- **Shared TechnologyFilter**: Single OpenAI client reused across personas for efficiency while maintaining persona-specific recommendations
- **Custom Exception Hierarchy**: Specific error types (ONetConnectionError, OpenAIAPIError, etc.) for better debugging
- **Three-Phase Generation**: Fetch → Render → Convert with accurate progress tracking
- **Graceful Degradation**: Continues operation when OpenAI unavailable, preserves occupational personas. (Verified 2026-12-03: a quota error is caught and reported as `Conversion_failed`, the persona files that did render are kept, and `generate` exits 1 if any role failed. `conversion_skipped`, meaning no OpenAI key, is not a failure.)
- **OpenAI model is configuration**: `Settings.openai_model` / `OPENAI_MODEL`, default `gpt-4.1-mini`. Must be a non-reasoning chat model: the calls pass `max_tokens` and `temperature`, which gpt-5* models reject.

## Test Commands
```bash
# Test suite (57 tests). Includes a flake8 undefined-name check.
venv/bin/python -m pytest

# Validate configuration (prints settings; does not call any API)
diocesan-persona-builder info

# Check the O*NET credentials work (live call, TLS verified, prints no secrets)
venv/bin/python check_onet_connection.py

# Single role, to a scratch directory, not output/
diocesan-persona-builder generate diocesan_roles_onet.csv --role "Diocese Administrative Assistant" --output-dir /tmp/dpb-smoke

# Full pipeline: ~122 roles, real O*NET and OpenAI calls, overwrites files. Ask first.
diocesan-persona-builder generate diocesan_roles_onet.csv --output-dir output
```
The roles CSV is `diocesan_roles_onet.csv` (a copy sits in `data/`; keep them identical).

## Rules for this repo
- Credentials come from `.env` only (`ONET_USERNAME`, `ONET_PASSWORD`, `OPENAI_API_KEY`, optional `OPENAI_MODEL`). Never write a literal credential into a script or test; the repo is public.
- Keep TLS verification on for the O*NET client.
- Validate O*NET codes against the live API when the CSV changes (an invalid code returns HTTP 422 "A valid O*NET-SOC code is required"). Codes follow the SOC 2018 based taxonomy.

## Output Structure
```
output/
├── occupational/persona_*.md    # Stage 1: O*NET-based personas
└── user/user_persona_*.md       # Stage 2: UX-focused personas
```
Before a session ends, update STATUS.md. Set the state, today's date, the current focus, up to three next actions, and any blockers.
