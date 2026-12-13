"""Asks for any missing keys, then starts the web app, or main.py if arguments are given."""
import subprocess
import sys
from pathlib import Path

root = Path(__file__).parent
env = root / ".env"
source = env if env.exists() else root / ".env.example"
values = dict(line.split("=", 1) for line in source.read_text(encoding="utf-8-sig").splitlines()
              if "=" in line and not line.startswith("#"))
for key in ("GROQ_API_KEY", "ADZUNA_APP_ID", "ADZUNA_APP_KEY"):
    while not values.get(key, "").strip():
        values[key] = input(f"Paste your {key} and press Enter: ").strip()
env.write_text("".join(f"{k}={v}\n" for k, v in values.items()), encoding="utf-8")

if len(sys.argv) > 1:
    command = [sys.executable, "main.py", *sys.argv[1:]]
else:
    command = [sys.executable, "-m", "streamlit", "run", "app.py",
               "--server.showEmailPrompt", "false", "--browser.gatherUsageStats", "false"]
sys.exit(subprocess.call(command, cwd=root))
