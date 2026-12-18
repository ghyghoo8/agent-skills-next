"""Review captured patches before running. Reuse M4 pristine tests and independent oracle."""
import json
from pathlib import Path
import runpy
import trial

HERE = Path(__file__).resolve().parent
replay = runpy.run_path(str(trial.M4/'comparison/replay.py'))['replay']
for line in (HERE/'maintenance.jsonl').read_text().splitlines():
    row = json.loads(line)
    if row['task']=='fix' and row['exit']==0 and row.get('patch'):
        print(row['arm'], replay(row))
