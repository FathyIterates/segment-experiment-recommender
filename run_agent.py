"""
Run the Segment and Experiment Recommender end to end.

  1. analyze.py builds output/summary.json from the source tables (all math happens there)
  2. Claude reads summary.json + playbook.md (+ decision_log.md if present) and writes recommendations
  3. check_citations.py verifies every cited number against summary.json

Requires: pip install anthropic pandas scipy ; export ANTHROPIC_API_KEY=...
Usage:    python run_agent.py
"""
import os
import subprocess
import sys
from pathlib import Path

import anthropic

ROOT = Path(__file__).parent
MODEL = os.environ.get("RECOMMENDER_MODEL", "claude-opus-5-5")

subprocess.run([sys.executable, str(ROOT / "analyze.py")], check=True)

system = (ROOT / "prompts" / "system_prompt.md").read_text()
parts = [
    "<playbook>\n" + (ROOT / "prompts" / "playbook.md").read_text() + "\n</playbook>",
    "<summary_json>\n" + (ROOT / "output" / "summary.json").read_text() + "\n</summary_json>",
]
log = ROOT / "decision_log.md"
if log.exists():
    parts.append("<decision_log>\n" + log.read_text() + "\n</decision_log>")
parts.append("Write this week's segment and experiment recommendations.")

client = anthropic.Anthropic()
# The model thinks before it writes, and thinking counts toward max_tokens.
# Streaming lets us allow a large limit without the request timing out.
with client.messages.stream(
    model=MODEL,
    max_tokens=32000,
    system=system,
    messages=[{"role": "user", "content": "\n\n".join(parts)}],
) as stream:
    msg = stream.get_final_message()
if msg.stop_reason == "max_tokens":
    print("WARNING: hit the output limit; recommendations may be cut off")
text = "".join(b.text for b in msg.content if b.type == "text")
out = ROOT / "output" / "recommendations.md"
out.write_text(text)
print(f"wrote {out}")

subprocess.run([sys.executable, str(ROOT / "check_citations.py"), str(out)], check=False)
