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
# Test suite (56 tests). Includes a flake8 undefined-name check.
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
