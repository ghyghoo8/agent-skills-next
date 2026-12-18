"""Run one installed trial via the existing discovery runner, in a fresh process."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'discovery/comparison'))
import paired


def run(trial):
    cases = json.loads((HERE / 'cases.json').read_text())
    cases += [c for c in paired.sample['CASES'] if c['id'] in ('plan', 'status', 'edit')]
    case = next(c for c in cases if c['id'] == trial[:-1])
    arm = trial[-1]
    if arm not in 'AB' or (arm == 'A' and case['id'] in ('fault', 'status', 'edit')):
        raise ValueError(trial)
    paired.sample['CASES'] = [case]
    paired.HERE = HERE
    with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as stdout:
        root = Path(folder).resolve()
        try:
            paired.run('0E' if arm == 'A' else '0D', root)
            result = json.loads(stdout.getvalue())
        except subprocess.TimeoutExpired as exc:
            partial = (exc.stdout or b'').decode(errors='replace').splitlines()
            events = [paired.observe(json.loads(s)) for s in partial if s.endswith('}')]
            result = dict(case=case['id'], exit=124, seconds=exc.timeout, events=events,
                          changed=None, error='timeout, final state unknown')
        result['trial'] = trial
        result['events'] = [e for e in result['events'] if e['type'] != 'item.started']
        output = json.dumps(result, ensure_ascii=False)
        output = output.replace(str(root), '<tmp>').replace(str(Path.home()), '<home>')
    print(output)
    return result['exit']


if __name__ == '__main__':
    sys.exit(run(sys.argv[1]))
