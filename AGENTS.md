# AGENTS.md

`ovos-simple-listener` is a small listener for OpenVoiceOS: wake word, VAD, capture and STT.
It is a library (`SimpleListener`) and a command that sends bus messages.
Downstream projects subclass `SimpleListener` and `ListenerCallbacks`, so these are public API.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_simple_listener/__init__.py` | `State`, `ListenerCallbacks`, `SimpleListener` |
| `ovos_simple_listener/__main__.py` | `OVOSCallbacks` and `main()`, the `ovos-simple-listener` command |
| `ovos_simple_listener/version.py` | Version block that the release workflows write |
| `test/unittests/` | Unit tests with mock microphone, VAD, STT, wake word and bus |
| `docs/` | User pages; `docs/check_examples.py` compares their tables with the source |

## Setup and test

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e . pytest pytest-cov ruff
.venv/bin/python -m pytest test/ --cov=ovos_simple_listener
.venv/bin/ruff check .
python3 docs/check_examples.py
```

`.github/workflows/build-tests.yml` builds the package and runs `test`.
`.github/workflows/coverage.yml` runs `test/` with coverage.
`.github/workflows/lint.yml` runs `ruff check`.
It takes a pinned `ruff` release from `OpenVoiceOS/gh-automations`, so another release can report other findings.
`docs/check_examples.py` needs only the standard library of Python 3.11 or later.

Other workflows check licenses, run `pip-audit`, check repository files, preview the release and publish.

## Rules

- Open pull requests against `dev`. A merge to `dev` publishes an alpha (`release_workflow.yml`).
- Do not edit `ovos_simple_listener/version.py`. Keep its `START_VERSION_BLOCK` markers.
- Use conventional pull request titles (`conventional-label.yml`).
- The tests fix these behaviors:
  - The timing defaults are 1.5, 1 and 8 seconds.
  - `State.WAITING_WAKEWORD` is 0 and `State.IN_COMMAND` is 2.
  - An STT error or an empty result calls `error_callback`, and the loop recovers.
  - The command sends the utterance as `SpecMessage.UTTERANCE`, and a `recognizer_loop:utterance` subscriber receives it.
- The tables in `docs/` mirror the source. Change them together with the code.
