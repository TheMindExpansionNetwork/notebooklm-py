# Jimsky Fork Strategy: notebooklm-py

## Repos

- Upstream: https://github.com/teng-lin/notebooklm-py
- Fork/origin: https://github.com/TheMindExpansionNetwork/notebooklm-py
- Local: `/opt/data/workspace/github-forks/notebooklm-py`

## Branch model

- `main`: tracks the fork default and should stay easy to sync with `upstream/main`.
- `jimsky/voice-research-pipeline`: Sonic/Jimsky integration branch for NotebookLM research → voice manifests → DramaBox/MindExpander handoff.
- `vendor-sync/YYYYMMDD`: future upstream merge/rebase branches.

## Safe upstream sync

```bash
git fetch upstream --prune
git fetch origin --prune
git checkout main
git pull --ff-only origin main
git checkout -b vendor-sync/upstream-$(date +%Y%m%d)
git merge upstream/main
```

Then rebase or merge the Jimsky branch only after tests pass. Never push to `upstream`; the push URL is disabled.

## Voice integration posture

The first branch is a scaffold and command generator. It does not start paid/GPU work by default. Live NotebookLM research requires Google auth; DramaBox voice generation requires Modal auth and explicit `--run-voice`.

## Hygiene

Keep these out of git:

- `.env` and auth stores/cookies
- NotebookLM private account/source exports unless intentionally sanitized
- model weights and caches
- generated frame dumps and large media batches
- raw private voice data
