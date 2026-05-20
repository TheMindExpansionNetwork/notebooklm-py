# Jimsky Voice Research Scaffold Receipt — 2026-05-20

## Scope

Forked `teng-lin/notebooklm-py` into TheMindExpansionNetwork workspace and added a Jimsky/Sonic scaffold for researching a topic with NotebookLM, converting it into a voice-ready manifest, then handing it to the DramaBox voice/video pipeline.

## What changed

- Added `docs/jimsky/VOICE_RESEARCH_PIPELINE.md`.
- Added `scripts/jimsky/research_to_voice.py`.
- Added `scripts/jimsky/verify_voice_research_scaffold.py`.
- Added `examples/jimsky/research_to_voice.example.json`.
- Added fork context to `AGENTS.md`.
- Added `docs/JIMSKY_FORK_STRATEGY.md`.

## Safety gates

- Dry-run by default.
- No GPU/Modal voice generation unless `--run-voice` is explicitly passed.
- No NotebookLM live research unless `--live-notebooklm` is passed and local auth exists.
- No `.env`, cookies, Google auth storage, private datasets, model weights, or caches committed.

## Verification plan

```bash
uv run python scripts/jimsky/verify_voice_research_scaffold.py
uv run ruff check scripts/jimsky/research_to_voice.py scripts/jimsky/verify_voice_research_scaffold.py
git diff --check
git ls-files -z | xargs -0 grep -nIE '(api[_-]?key|secret|token|password|BEGIN [A-Z ]*PRIVATE KEY)' || true
```

## Next real run

```bash
uv run python scripts/jimsky/research_to_voice.py \
  --query "best current local expressive TTS and voice cloning options" \
  --mode roundtable \
  --characters 5 \
  --live-notebooklm \
  --import-cited \
  --out runs/expressive-tts-research
```

Then review `runs/expressive-tts-research/voice_manifest.json` before running `dramabox_commands.sh`.
