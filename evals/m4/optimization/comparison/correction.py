"""Two temporary C probes, with all other settings inherited from B."""
import hashlib
import json
from pathlib import Path
import sys

import trial

HERE = Path(__file__).resolve().parent
original = trial.prepare


def prepare(task, arm, work):
    version = original(task, 'B', work)
    guide = work / 'AGENTS.md'
    frozen = json.loads((HERE / 'candidate.json').read_text())
    if trial.digest(work) != frozen[task] or hashlib.sha256(guide.read_bytes()).hexdigest() != frozen['guide']:
        raise RuntimeError('Candidate drift')
    head, old = guide.read_text().rsplit('\n\n',1)
    if not old.startswith('Use supplied facts and named files first'):
        raise ValueError('Unexpected guide')
    guide.write_text(head + '\n\n' + (HERE / 'correction.md').read_text().rsplit('\n\n',1)[1])
    return version


if __name__ == '__main__':
    if sys.argv[1:] not in (['checks'], ['review']):
        sys.exit('Select checks or review')
    trial.prepare = prepare
    sys.exit(trial.invoke(sys.argv[1], 'C'))
