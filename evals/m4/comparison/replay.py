"""Reconstruct reviewed candidate diffs and check them against the unchanged historical tests."""
from pathlib import Path
import hashlib
import json
import subprocess
import tempfile

from fixtures import checks, HERE, TASKS, materialize


def replay(row):
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp).resolve() / 'work'
        task = TASKS['fix']
        materialize(task, work)
        impl = work / task['files'][0]
        if row['changed'] != [task['files'][0]]:
            raise ValueError('Candidate did not stay within the permitted path')
        subprocess.run(['git', 'apply', '--whitespace=nowarn', '-'], input=row['patch'],
                       text=True, cwd=work, check=True)
        if hashlib.sha256(impl.read_bytes()).hexdigest() != row['candidate_sha256']:
            raise ValueError('Candidate differs from captured implementation')
        return checks(work)


if __name__ == '__main__':
    for line in (HERE / 'observations.jsonl').read_text().splitlines():
        row = json.loads(line)
        if row['task'] == 'fix' and row['exit'] == 0 and row.get('patch'):
            print(row['arm'], replay(row))
