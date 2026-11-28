# ECC phase 2 — runtime integration pilots

Local source review: ECC snapshot 4adeee6732a12d1540f49a4d50a38ce8c97f9a53. Reviewed high-risk passages in continuous-learning-v2/hooks/observe.sh (tool input/output serialization), agents/observer-loop.sh (Claude CLI subprocess), delivery-gate/hooks/quality-gate.py (full transcript inspection), and .codex/yolo.config.toml (approval_policy never). These are not vulnerabilities by themselves; none are installed or enabled. The local adaptations deliberately avoid raw transcripts, provider subprocesses and changes to approval policy.

## Native Codex
Codex CLI 0.171.0: official source tag rust-v0.171.0, dereferenced commit ccf9be8cc458bd6b8336fe84d68d8893f2691a5e. The installed binary generated its own 331-file app-server schema; hooks/list and skills/list returned successfully. The user profile reports 11 enabled namespaced laboratory skills and no production hooks. The isolated test config discovered three hooks with untrusted status. This is not proof of live execution: no trust bypass was used. See https://developers.openai.com/plugins/build/plugins and https://developers.openai.com/blog/eval-skills .

The observer stores only an allowlisted event name, HMAC pseudonyms of session/turn/tool IDs, an allowlisted tool category, and Stop reentry status. It has explicit initialization, private files, no automatic trust, no transcript reads, no provider invocation and a 10 MB ceiling. It is experimental, not installed in the distributed plugin. Before activation, review trust in the actual client and verify lifecycle execution with a fixture. Never include the observer key or event logs in a release.

The Codex trace classifier preserves only counts, completion status and candidate read-shaped commands; these are not proof of skill loading. A real independent negative turn completed without tool calls; a positive turn timed out. These are not ChatGPT L4 evidence.

## Delivery and capability contracts
The read-only supervisor audit distinguishes successful local report hashes from recipient confirmation. The capability matrix distinguishes discovery, configuration, testing, E2E validation and cost classification per surface. Neither utility grants capabilities, runs jobs or changes policy. A hash is not proof of truth or provenance. Use independent evidence.

## Validation
Run `python3 -m unittest discover -s tests -p 'test_ecc_*.py'` and the full existing suite. Experimental files remain outside the skill package. Integration, distribution, actual hook trust, recipient confirmation and independent ChatGPT L4 remain separate acceptance criteria.
