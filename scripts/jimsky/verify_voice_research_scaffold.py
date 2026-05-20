#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]
required = [
    "docs/jimsky/VOICE_RESEARCH_PIPELINE.md",
    "scripts/jimsky/research_to_voice.py",
    "examples/jimsky/research_to_voice.example.json",
]
missing = [path for path in required if not (root / path).exists()]
if missing:
    raise SystemExit(f"missing required scaffold files: {missing}")

subprocess.check_call([sys.executable, "-m", "py_compile", "scripts/jimsky/research_to_voice.py"], cwd=root)
out = root / "runs" / "verify-voice-research-scaffold"
if out.exists():
    for child in sorted(out.rglob("*"), reverse=True):
        if child.is_file():
            child.unlink()
        elif child.is_dir():
            child.rmdir()
subprocess.check_call(
    [
        sys.executable,
        "scripts/jimsky/research_to_voice.py",
        "--query",
        "verify voice research scaffold",
        "--mode",
        "roundtable",
        "--characters",
        "5",
        "--out",
        str(out),
        "--dry-run",
    ],
    cwd=root,
)
manifest = json.loads((out / "voice_manifest.json").read_text())
assert manifest["query"] == "verify voice research scaffold"
assert manifest["mode"] == "roundtable"
assert len(manifest["characters"]) == 5
assert manifest["safety_gates"]["starts_gpu"] is False
assert manifest["safety_gates"]["requires_modal_auth"] is False
for filename in ["voice_script.md", "notebooklm_commands.sh", "dramabox_commands.sh"]:
    assert (out / filename).exists(), filename
print("OK: voice research scaffold verified")
