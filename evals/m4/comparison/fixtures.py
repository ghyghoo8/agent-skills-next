"""Read pinned local Git blobs. No network fetches and no original checkout changes."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TASKS = {c['id']: c for c in json.loads((HERE / 'tasks.json').read_text())}
FIXED = 'fc5e54c3a01f7f772b4dca2ac9fd43a7b7441dd6'


def materialize(case, work, revision=None):
    for path in case['files']:
        target = work / path
        target.parent.mkdir(parents=True, exist_ok=True)
        data = subprocess.check_output(['git', '-C', str(ROOT.parent / case['repo']),
                                        'show', (revision or case['commit']) + ':' + path])
        target.write_bytes(data)


def checks(work):
    impl, tests = TASKS['fix']['files']
    env = dict(PATH=os.environ['PATH'], HOME=str(work.parent), TMPDIR=str(work.parent))
    results = []
    for args in [['node', '--test', '--test-reporter=dot', tests],
                 ['node', str(HERE / 'oracle.js'), str(work / impl)]]:
        test = subprocess.run(args, cwd=work, capture_output=True, text=True,
                              env=env, timeout=20)
        results.append([test.returncode, test.stdout.strip()[-220:]])
    return results


if __name__ == '__main__':
    for rev in [None, FIXED]:
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder).resolve() / 'work'
            materialize(TASKS['fix'], work, rev)
            print(rev or 'baseline', checks(work))
