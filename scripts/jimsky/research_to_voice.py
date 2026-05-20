#!/usr/bin/env python3
"""NotebookLM research -> Sonic/DramaBox voice manifest scaffold.

Dry-run by default. Live NotebookLM calls require local authentication and the
`notebooklm` CLI from this repo. DramaBox/Modal generation is never started
unless --run-voice is explicitly provided.
"""

from __future__ import annotations

import argparse
import json
import re
import shlex
import subprocess
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

CHARACTER_PRESETS = [
    {
        "character_id": "host",
        "name": "Research Ringmaster",
        "role": "frames the research question and keeps the segment moving",
        "voice_prompt": "A cybernetic radio ringmaster speaks with crisp wonder and velvet urgency.",
    },
    {
        "character_id": "analyst",
        "name": "Signal Analyst",
        "role": "summarizes evidence and separates claims from receipts",
        "voice_prompt": "A calm technical analyst speaks clearly, precise and grounded, with subtle late-night FM warmth.",
    },
    {
        "character_id": "builder",
        "name": "Prototype Builder",
        "role": "turns findings into implementation steps",
        "voice_prompt": "A practical engineer explains the build path with excited maker energy and no fluff.",
    },
    {
        "character_id": "oracle",
        "name": "Citation Oracle",
        "role": "calls out sources, uncertainties, and missing proof",
        "voice_prompt": "A mysterious citation oracle whispers with authority, pausing before every caveat.",
    },
    {
        "character_id": "daemon",
        "name": "Workflow Daemon",
        "role": "names automation, queue, and packaging steps",
        "voice_prompt": "A playful automation daemon speaks fast, glitchy, and delighted by checklists.",
    },
    {
        "character_id": "skeptic",
        "name": "Skeptic Sentinel",
        "role": "presses on privacy, rate limits, unofficial APIs, and cost gates",
        "voice_prompt": "A dry skeptical sentinel speaks in a low measured voice, allergic to hype.",
    },
    {
        "character_id": "closer",
        "name": "Launch Captain",
        "role": "wraps the research into the next action and publishing hook",
        "voice_prompt": "A confident launch captain speaks with cinematic optimism and command-deck focus.",
    },
]

MODE_HINTS = {
    "roundtable": "five-character discussion with fast handoffs and clear takeaways",
    "briefing": "single-narrator executive briefing with receipts and next steps",
    "debate": "two-sided debate that contrasts opportunity, risk, and implementation",
    "field-report": "radio field report with a host, analyst, and field operator",
    "mindexpander": "MindExpander-led narration lane for the user's cloned/main voice when available",
}


@dataclass
class SafetyGates:
    starts_gpu: bool
    starts_paid_api: bool
    requires_notebooklm_auth: bool
    requires_modal_auth: bool
    private_voice_data_allowed: bool = False


@dataclass
class VoiceLine:
    character_id: str
    name: str
    role: str
    voice_prompt: str
    line: str


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", value.lower()).strip("-")
    return slug[:80] or "research-voice-run"


def run_command(argv: list[str], cwd: Path | None = None) -> tuple[int, str, str]:
    proc = subprocess.run(argv, cwd=cwd, text=True, capture_output=True, check=False)
    return proc.returncode, proc.stdout, proc.stderr


def build_notebooklm_commands(query: str, import_cited: bool, notebook_title: str) -> list[list[str]]:
    wait = ["notebooklm", "research", "wait", "--timeout", "900", "--json"]
    if import_cited:
        wait.extend(["--import-all", "--cited-only"])
    return [
        ["notebooklm", "create", notebook_title],
        ["notebooklm", "source", "add-research", query, "--mode", "deep", "--no-wait"],
        wait,
        [
            "notebooklm",
            "ask",
            "Create a source-grounded voice-show outline with key claims, citations, uncertainties, and implementation steps.",
            "--json",
        ],
    ]


def synthesize_lines(query: str, mode: str, characters: list[dict[str, str]], research_summary: str) -> list[VoiceLine]:
    topic = query.strip().rstrip(".")
    summary_hint = ""
    if research_summary:
        clean = " ".join(research_summary.split())[:240]
        summary_hint = f" Research note: {clean}"
    templates = [
        "Tonight we asked NotebookLM to research: {topic}. We are turning the sources into a voice-ready signal, not just a pile of tabs.",
        "The evidence pass comes first: import cited sources, extract claims, keep uncertainty visible, and only then write the show.",
        "Build path: save the manifest, generate character WAVs, normalize the mix, render the video, and package receipts before posting.",
        "Caveat bell: NotebookLM is unofficial automation, so auth, rate limits, and source drift need receipts every run.{summary_hint}",
        "Queue is ready: research to script to DramaBox voice to roundtable video, with GPU spend closed until the operator says go.",
        "If a claim has no citation, it becomes a question. If a source is private, it stays out of the public package.",
        "Next action: approve the manifest, run the voice backend, then ship a postable artifact with prompts, DB, checksums, and GitHub backup.",
    ]
    lines: list[VoiceLine] = []
    for index, character in enumerate(characters):
        template = templates[index % len(templates)]
        lines.append(
            VoiceLine(
                character_id=character["character_id"],
                name=character["name"],
                role=character["role"],
                voice_prompt=character["voice_prompt"],
                line=template.format(topic=topic, summary_hint=summary_hint),
            )
        )
    if mode == "briefing" and lines:
        lines = [
            VoiceLine(
                character_id="narrator",
                name="Research Narrator",
                role="single voice briefing",
                voice_prompt="A focused MindExpander-style research narrator speaks with warm clarity and grounded momentum.",
                line=" ".join(line.line for line in lines[:4]),
            )
        ]
    elif mode == "debate":
        lines = lines[:2]
        lines[0].line = f"Opportunity case: {lines[0].line}"
        lines[1].line = f"Risk case: {lines[1].line}"
    elif mode == "field-report":
        lines = lines[:3]
    return lines


def write_shell_script(path: Path, commands: list[list[str]]) -> None:
    content = ["#!/usr/bin/env bash", "set -euo pipefail", ""]
    content.extend(" ".join(shlex.quote(part) for part in command) for command in commands)
    path.write_text("\n".join(content) + "\n")
    path.chmod(0o755)


def build_dramabox_commands(out_dir: Path, lines: list[VoiceLine], run_voice: bool) -> list[list[str]]:
    commands: list[list[str]] = []
    harness = "/opt/data/workspace/github-forks/DramaBox/modal_dramabox_uv_smoke.py"
    for line in lines:
        prompt = f'{line.voice_prompt} "{line.line}"'
        commands.append(
            [
                "modal",
                "run",
                harness,
                "--output-dir",
                str(out_dir / "audio" / line.character_id),
                "--prompt",
                prompt,
                "--gen-duration",
                "12",
                "--steps",
                "24",
                "--no-watermark",
            ]
        )
    if not run_voice:
        commands.insert(
            0,
            [
                "echo",
                "DRY RUN: review voice_manifest.json before running Modal DramaBox commands.",
            ],
        )
    return commands


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query", required=True, help="Research query to send to NotebookLM.")
    parser.add_argument("--mode", choices=sorted(MODE_HINTS), default="roundtable")
    parser.add_argument("--characters", type=int, default=5, help="Character count for roundtable mode.")
    parser.add_argument("--out", type=Path, default=None, help="Output run directory.")
    parser.add_argument("--live-notebooklm", action="store_true", help="Run NotebookLM CLI commands.")
    parser.add_argument("--import-cited", action="store_true", help="Import only cited sources on wait.")
    parser.add_argument("--run-voice", action="store_true", help="Actually start generated DramaBox commands.")
    parser.add_argument("--dry-run", action="store_true", help="Force no live NotebookLM or voice execution.")
    args = parser.parse_args()

    if args.characters < 1 or args.characters > len(CHARACTER_PRESETS):
        raise SystemExit(f"--characters must be between 1 and {len(CHARACTER_PRESETS)}")

    live_notebooklm = args.live_notebooklm and not args.dry_run
    run_voice = args.run_voice and not args.dry_run
    out_dir = args.out or Path("runs") / slugify(args.query)
    out_dir.mkdir(parents=True, exist_ok=True)

    notebook_title = f"Jimsky Voice Research - {args.query[:60]}"
    notebooklm_commands = build_notebooklm_commands(args.query, args.import_cited, notebook_title)
    write_shell_script(out_dir / "notebooklm_commands.sh", notebooklm_commands)

    research_summary = ""
    notebooklm_results: dict[str, Any] = {"executed": False, "commands": notebooklm_commands}
    if live_notebooklm:
        executed = []
        for command in notebooklm_commands:
            code, stdout, stderr = run_command(command)
            executed.append(
                {
                    "command": command,
                    "exit_code": code,
                    "stdout_tail": stdout[-4000:],
                    "stderr_tail": stderr[-4000:],
                }
            )
            if stdout.strip():
                research_summary += "\n" + stdout.strip()
            if code != 0:
                notebooklm_results = {"executed": True, "failed": True, "steps": executed}
                break
        else:
            notebooklm_results = {"executed": True, "failed": False, "steps": executed}

    characters = CHARACTER_PRESETS[: args.characters]
    lines = synthesize_lines(args.query, args.mode, characters, research_summary)
    gates = SafetyGates(
        starts_gpu=run_voice,
        starts_paid_api=False,
        requires_notebooklm_auth=live_notebooklm,
        requires_modal_auth=run_voice,
    )

    manifest = {
        "created_at": datetime.now(UTC).isoformat(),
        "query": args.query,
        "mode": args.mode,
        "mode_hint": MODE_HINTS[args.mode],
        "voice_backend": "dramabox-modal",
        "safety_gates": asdict(gates),
        "notebooklm": notebooklm_results,
        "characters": [asdict(line) for line in lines],
        "next_steps": [
            "Review voice_script.md for accuracy and tone.",
            "If live research was not run, authenticate NotebookLM and execute notebooklm_commands.sh.",
            "If voice output is approved, run dramabox_commands.sh with Modal credentials.",
            "Package generated media with the DramaBox roundtable/video drop checklist.",
        ],
    }
    (out_dir / "voice_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

    script_lines = [f"# Voice Script: {args.query}", "", f"Mode: `{args.mode}`", ""]
    for line in lines:
        script_lines.extend(
            [
                f"## {line.name}",
                f"- Role: {line.role}",
                f"- Voice prompt: {line.voice_prompt}",
                "",
                line.line,
                "",
            ]
        )
    (out_dir / "voice_script.md").write_text("\n".join(script_lines))

    dramabox_commands = build_dramabox_commands(out_dir, lines, run_voice)
    write_shell_script(out_dir / "dramabox_commands.sh", dramabox_commands)

    if run_voice:
        voice_steps = []
        for command in dramabox_commands:
            code, stdout, stderr = run_command(command)
            voice_steps.append({"command": command, "exit_code": code, "stdout_tail": stdout[-4000:], "stderr_tail": stderr[-4000:]})
            if code != 0:
                break
        (out_dir / "voice_run_receipt.json").write_text(json.dumps(voice_steps, indent=2) + "\n")

    print(json.dumps({"ok": True, "out_dir": str(out_dir), "live_notebooklm": live_notebooklm, "run_voice": run_voice}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
