# Jimsky Voice Research Pipeline

## North star

Turn a NotebookLM research query into a sourced, reusable Sonic Forage voice/video drop: research first, save the evidence, write a tight spoken script, then route that script into the DramaBox/voice stack for character performance.

## Why this fork

`notebooklm-py` already provides the pieces we need:

- `notebooklm source add-research "QUERY" --mode deep --no-wait` starts web/Drive research.
- `notebooklm research wait --import-all --cited-only --json` waits for results and imports cited sources.
- `notebooklm ask` and `notebooklm generate report` can turn the notebook into structured summaries/scripts.
- `notebooklm download ...` can export generated artifacts.

The Jimsky/Sonic layer adds the missing production bridge: a manifest that maps research output to voice personas, spoken lines, receipts, and a later DramaBox/HyperFrames video drop.

## Pipeline shape

```text
research query / source URLs / PDFs
        ↓
NotebookLM notebook + imported cited sources
        ↓
research report + citations + source metadata
        ↓
voice script manifest
        ↓
DramaBox character WAVs / MindExpander voice lane
        ↓
roundtable / explainer / radio-show video package
        ↓
private GitHub receipt + prompt DB + checksums
```

## Voice modes

- `roundtable`: 3-7 characters discuss the research with distinct voice prompts.
- `briefing`: one clear narrator gives a sourced executive briefing.
- `debate`: two voices argue opposing interpretations.
- `field-report`: reporter + analyst + daemon/oracle style Sonic Forage segment.
- `mindexpander`: reserved lane for the user's cloned/main MindExpander voice when available.

## Safety / cost gates

This scaffold is closed by default:

- `starts_gpu=false` unless `--run-voice` is passed.
- `starts_paid_api=false` unless the operator explicitly chooses a backend that spends.
- `requires_notebooklm_auth=true` for live research.
- `requires_modal_auth=true` for DramaBox generation.
- `raw private voice datasets` stay outside the repo.
- Generated voice/video can be committed only as curated review artifacts, not caches or model weights.

## First build increment

This branch adds `scripts/jimsky/research_to_voice.py`:

- Dry-run by default.
- Generates an executable plan and a reusable manifest.
- Can optionally call the local `notebooklm` CLI for live research when authenticated.
- Writes output under `runs/<slug>/`.
- Produces `voice_manifest.json`, `voice_script.md`, `notebooklm_commands.sh`, and `dramabox_commands.sh`.

## Example dry run

```bash
uv run python scripts/jimsky/research_to_voice.py \
  --query "latest open source realtime voice cloning for creative agents" \
  --mode roundtable \
  --characters 5 \
  --out runs/realtime-voice-research \
  --dry-run
```

## Example live research lane

```bash
# One-time auth prerequisite:
uv run notebooklm login
uv run notebooklm auth check --test --json

# Research and prepare voice scripts; does not start DramaBox unless --run-voice is added.
uv run python scripts/jimsky/research_to_voice.py \
  --query "best current local expressive TTS and voice cloning options" \
  --mode roundtable \
  --characters 5 \
  --live-notebooklm \
  --import-cited \
  --out runs/expressive-tts-research
```

## DramaBox handoff

For now this script prepares the handoff commands. The known-good DramaBox harness lives at:

```text
/opt/data/workspace/github-forks/DramaBox/modal_dramabox_uv_smoke.py
```

After a manifest is approved, run the generated `dramabox_commands.sh` from the Hermes machine with Modal credentials loaded, then package the result with the `dramabox-modal-serverless` roundtable/video drop checklist.

## Acceptance criteria for the first implementation

- The script can run in dry-run mode without NotebookLM auth.
- It writes a valid JSON manifest with query, mode, characters, source notes, voice prompts, and safety gates.
- It writes shell command files without secrets.
- It does not start GPU/Modal work by default.
- It passes `uv run python scripts/jimsky/research_to_voice.py --dry-run ...` and `python -m py_compile`.
