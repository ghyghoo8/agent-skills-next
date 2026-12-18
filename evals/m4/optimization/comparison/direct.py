"""D adds one generic caller pointer to four temporary B projects."""
from pathlib import Path
import hashlib
import json
import sys

import behavior

HERE = Path(__file__).resolve().parent
original = behavior.trial.prepare


def prepare(task, arm, work):
    version = original(task, arm, work)
    guide = work/'AGENTS.md'
    pin = json.loads((HERE/'candidate.json').read_text())
    if hashlib.sha256(guide.read_bytes()).hexdigest()!=pin['guide'] or behavior.trial.digest(behavior.trial.pair.ROOT/'plugins/agent-skills-next')!=pin['plugin']:
        raise RuntimeError('B package or rules changed')
    target = behavior.CASES[task]['target']
    with guide.open('a') as f:
        f.write(f'For this task read .agents/skills/{target}/SKILL.md.\n')
    return version


if __name__ == '__main__':
    if sys.argv[1:] not in (['drift'],['performance'],['ui'],['regression']):
        sys.exit('Select drift, performance, ui or regression')
    behavior.trial.prepare = prepare
    sys.exit(behavior.run(sys.argv[1]))
