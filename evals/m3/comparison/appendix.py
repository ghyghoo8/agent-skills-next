"""Five B-only checks, each in an independent process. Reuse the fixed paired runner."""
import contextlib
import io
import json
import tempfile
import subprocess
from pathlib import Path
import sys

import run

HERE = Path(__file__).resolve().parent
data = json.loads((HERE / 'appendix.json').read_text())


def main(name):
    paired = run.paired
    old = [case for case in paired.sample['CASES'] if case['id'] in ('choice', 'stop')]
    cases = old + [dict(case, files=data['files']) for case in data['cases']]
    case = next(item for item in cases if item['id'] == name)
    # The upstream sandbox selector uses id == edit for the single writable case.
    paired.sample['CASES'] = [dict(case, id='edit' if name == 'feature' else name)]
    paired.HERE = HERE
    observe = paired.observe

    def check_result(event):
        item = event.get('item', {})
        if 'check.py' in item.get('command', '') and 'aggregated_output' in item:
            item['samples'] = [text for text in item['aggregated_output'].splitlines()
                               if text.startswith(('0 (', 'None (', '2 (', 'mismatch', 'verified'))]
        return observe(event)

    paired.observe = check_result
    with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()) as out:
        root = Path(d).resolve()
        try:
            code = paired.run('0D', root)
            result = json.loads(out.getvalue())
        except subprocess.TimeoutExpired as exc:
            partial = (exc.stdout or b'').decode(errors='replace').splitlines()
            code = 124
            result = dict(exit=code, seconds=exc.timeout, changed=None,
                          events=[check_result(json.loads(s)) for s in partial if s.endswith('}')])
        if name == 'feature':
            target = root / 'work/counts.py'
            if target.is_file() and not target.is_symlink():
                result['counts'] = target.read_text()
        result.update(trial=name+'B', case=name)
        result['events'] = [e for e in result['events'] if e['type'] != 'item.started']
        output = json.dumps(result, ensure_ascii=False)
    print(output.replace(str(root), '<tmp>').replace(str(Path.home()), '<home>'))
    return code


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
