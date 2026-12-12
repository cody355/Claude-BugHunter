# tests/permission_check.py
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
import agent

task = (
    "Use the Bash tool to run exactly this command and report only its printed output: "
    "python3 -c \"print(31337*3)\""
)

r = agent.run_agent(task, max_turns=3, timeout=180)
out = str(r)
# 94011 only appears if the command actually ran; the command text itself does not contain it.
print("RAN: python3 executed under current engine settings" if "94011" in out else "BLOCKED: python3 did not run")
print(out[:400])
