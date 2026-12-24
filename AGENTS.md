# ovos-skill-count

An OpenVoiceOS skill that counts aloud to a number, or until the user says "stop".

## Map

| Path | What it holds |
| :--- | :--- |
| `ovos_skill_count/__init__.py` | the whole skill: `CountSkill`, one intent handler, stop support |
| `ovos_skill_count/locale/<lang>/` | `count_to_n.intent`, `.voc` files and `.dialog`. Some languages also have `count_to_n.blacklist` and `number.entity` |
| `ovos_skill_count/version.py` | the version, which the release workflows write |
| `pyproject.toml` | dependencies, `test` extra, `opm.skill` entry point `ovos-skill-count.openvoiceos` |
| `test/unittests/` | loading, number reading, vocabulary and locale file checks |
| `test/end2end/` | routing and speech tests on a MiniCroft, with golden and negative utterances |
| `docs/` | user pages, and `check_examples.py`, which compares their tables with the code |

## Setup and tests

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/pytest test/unittests        # .github/workflows/build-tests.yml and coverage.yml
.venv/bin/pytest test/end2end          # .github/workflows/ovoscope.yml
uvx ruff check .                       # .github/workflows/lint.yml
python3 docs/check_examples.py         # documentation tables
```

## Rules that a test or a workflow enforces

Locale files:

- `@intent_handler` names each `.intent` file, and `speak_dialog` names each `.dialog` file (`test_resource_names.py`).
- A `.voc`, `.intent` or `.dialog` file holds no line twice after case, punctuation and spaces fold (`test_locale_lines_are_token_unique.py`).

Tests and releases:

- Each locale with an intent file has a `golden_utterances_<lang>.jsonl` file (`test_golden_utterances.py`).
- Each language with negative rows also has golden rows (`test_golden_utterances.py`).
- Each locale ships each `.intent` file of `en-US` (`test_golden_utterances.py`).
- At least 85 % of the routing checks pass (`ovoscope_min_routing_rate` in `pyproject.toml`).
- The `en-US` locale exists (`.github/workflows/skill-check.yml`).

## Traps

- "Count forever" mode comes from `infinity.voc`, not from the intent file. Each open-ended sample line needs a word from that file.
- The count loop runs inside the handler and calls `time.sleep(1)` after each number, so a test of a long count patches `time`.
- A test of a count without a limit must stop it, from a patched `speak` or with the count on a thread.
- The release workflows write `version.py` (`release_workflow.yml`, `publish_stable.yml`). Do not edit it by hand.
