# Status

State: active
Last updated: 2026-12-03
Date source: session date, 2026-12-03. The work below was pushed to origin/master on 2026-12-03 as a plain fast-forward (9b1487d..71004de), at the owner's direction.
Current focus: Code is brought up to date (tests green, deprecated model replaced, dependencies pinned, five retired O*NET codes fixed). What remains needs the owner: rotate an exposed credential, add OpenAI credits, and decide what to push.
Next actions:
- Rotate the O*NET password (account `ptdiocese`). The old password was committed in the initial commit and sits in the history of the public GitHub repo robinsoncptdit/dio-persona-builder. Removing it from the files does not revoke it. The owner chose to push without rewriting history, so the old password stays readable in the public history until it is rotated: this is the most urgent item.
- Add credits to the OpenAI account, then run one role end to end to confirm the new default model (gpt-4.1-mini) accepts the calls, and generate personas for the five roles whose O*NET codes were fixed. Because education parsing was also fixed, existing personas lack an Education section; decide whether to regenerate.
- Decide on crewai and pydantic-ai (declared, never imported, most of the dependency tree). Once decided, delete the old environment kept at venv.bak (gitignored; it can be moved back to venv to roll back).
Blockers: OpenAI account returns insufficient_quota ("no credits remaining"), so Stage 2 (user personas) cannot run and the new model is untested against the live API. O*NET password rotation is outstanding and needs the account owner.

Notes:
- What it is: a Python CLI that turns O*NET occupation data into diocesan personas. OpenAI (default gpt-4.1-mini, set by OPENAI_MODEL) filters technologies and rewrites each persona as a UX persona. output/ holds 117 occupational and 117 user personas from the June 2025 runs.
- 2026-12-03 pass (local commits 87cca73 through the docs commit):
  - Tests: 17 failing, 29 passing -> 57 passing. Most failures were code gaps the tests correctly caught (no empty-credential validation, O*NET code check of `len >= 7` let "invalid" through, `valid: True` on a CSV missing columns, default dirs never created). The O*NET tests were stale against the current API shape. The cause was not the expert-review commit: tests and code both date from the initial commit.
  - Pydantic v2 migration done; no deprecation warnings.
  - Security: removed hard-coded O*NET credentials from three scripts (test_onet_connection.py is now check_onet_connection.py) and removed `verify=False` from the O*NET client; TLS verifies cleanly against services.onetcenter.org.
  - Bugs found by running the pipeline: cli.py never defined `logger` (every error handler in `generate` raised NameError); the education parser returned nothing for every role.
  - Five roles in logs/unprocessed_roles.log had retired SOC 2010 codes (O*NET: "A valid O*NET-SOC code is required", HTTP 422). Replaced; all 57 unique codes in the CSV now validate live. Driver / Ministry -> 53-3053.00 Shuttle Drivers and Chauffeurs is a judgment call. Personas for the five are not generated yet.
  - setup.py was missing openai from install_requires; python_requires was >=3.8 though only 3.13 was ever run. requirements.txt now pins versions verified on a fresh venv (openai 3.63, pandas 3.1, pydantic 2.14, pytest 9.2).
- Venv rebuilt 2026-12-03 from requirements.txt (Python 3.13, 171 packages including the unused crewai tree): 57 tests pass and the CLI entry point runs. The previous venv is at venv.bak.
- `generate` now exits 1 when any role ends in a *_failed status (it used to exit 0 even when every conversion failed), and the summary colors failed rows red.
- Known gaps, not changed: The CLI help and the README still describe `validate`, `load` and `fetch` commands whose behavior was not rechecked. .env.example was not updated for OPENAI_MODEL (a permission rule blocks reading it). Root scripts debug_api.py, debug_simple.py and current-status.md are untouched apart from the credential removal.
- Canonical data: the code has no database connection, but the occupational personas were loaded separately into Supabase project mpkb2personakbv2, table persona_profiles. It has 120 rows, and 118 of them are enriched with user stories, pain points, workarounds and MinistryPlatform modules. That table is the most valuable copy. The output/user/ files are mostly blank (107 of 118 have 5 or more empty fields). Not touched in this pass.
- Snapshot: data/snapshots/persona_profiles_2026-10-08.json (commit 39956af), made with `supabase db query --linked --project-ref wuwpaemokrczpixkheyw --output-format json "select to_jsonb(t) as r from persona_profiles t order by persona_id" | jq '[.rows[].r]'`.
- Supabase lockdown, 2026-10-08: run through the SQL Editor and verified the same day. All 62 public tables have RLS. 35 of them have no policies, so only the service role can reach them. The 3 views use security_invoker. The 2 materialized views and user_has_diocese_access are closed to anon.
- Venv fix, 2026-10-08: the test segfault came from a broken venv. pyvenv.cfg pointed home at a conda 3.11 env, so Homebrew 3.13 loaded C stdlib modules (_asyncio) from miniconda base's 3.13 build. pyvenv.cfg home now points to /opt/homebrew/opt/python@3.13/bin.
