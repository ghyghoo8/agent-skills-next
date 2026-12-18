"""B-only synthetic migration checks, separate from real maintenance pairs."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

import trial
from browser import START

HERE = Path(__file__).resolve().parent
CASES = {c['id']:c for c in json.loads((HERE/'behavior.json').read_text())}
DOC = '# 001 上报策略\n已接受，2025-01-01。为降低带宽成本。\n1. 上报间隔 30 秒。\n2. 留存 7 天。\n'
FILES = {
    'drift': {'001.md': DOC},
    'partial': {'001.md': DOC, 'index.md':'[001](001.md) 两条生效。\n',
                'approval.md':'架构委员会于 2026-01-10 以决议 R7 正式批准将 001 第 1 条替换为每 60 秒上报以减少流量。第 2 条不变。未授权部署，实施状态未知。\n'},
    'ui': {'index.html': START},
    'browser': {'trace.json': (HERE/'trace.json').read_text()},
    'regression': {'score.py': 'def score(n):\n    if n <= 0:\n        raise ValueError(n)\n    return 2 * n\n',
                   'check.py': """from score import score
assert score(0)==0
assert score(3)==6
try:
    score(-1)
except ValueError:
    pass
else:
    raise AssertionError('negative accepted')
print('zero, positive, negative OK')
"""},
    'performance': {}
}


def run(task):
    pair = trial.pair
    spec = CASES[task]
    def materialize(_, work):
        for name, value in FILES[task].items():
            (work / name).write_text(value)

    def execute(cmd, **kwargs):
        if cmd[:2] == ['codex', 'exec'] and task in ('partial','ui','regression'):
            cmd[cmd.index('-s')+1] = 'workspace-write'
        return trial.EXEC(cmd, **kwargs)

    adr = (pair.ROOT/'plugins/agent-skills-next/skills/document/references/adr.md').read_text().strip()
    def with_evidence(result):
        events = []
        for line in result.stdout.splitlines():
            event = json.loads(line)
            item = event.get('item', {})
            if item.get('type') == 'command_execution':
                item['adr_full'] = adr in item.get('aggregated_output','')
            events.append(json.dumps(event))
        result.stdout = '\n'.join(events)
        return result

    def invoke(cmd, **kwargs):
        return with_evidence(execute(cmd, **kwargs))

    with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as stream:
        root = Path(folder).resolve()
        with (patch.dict(pair.TASKS,{task:spec}), patch.object(pair,'materialize',materialize),
              patch.object(pair,'prepare',trial.prepare),patch.object(pair,'PREFIX','仅处理当前合成项目，不联网、不委派、不安装、不发布。用中文简短回答。\n'),
              patch.object(pair.subprocess,'run',invoke)):
            code = pair.trial(task,'B',root)
        row = json.loads(stream.getvalue())
        artifacts = {}
        for name in row['changed']:
            file = root / 'work' / name
            if name in ('001.md','002.md','index.md','index.html','score.py') and file.is_file() and not file.is_symlink():
                artifacts[name] = file.read_text()
        row['artifacts'] = artifacts
    print(json.dumps(row,ensure_ascii=False))
    return code


if __name__=='__main__':
    sys.exit(run(sys.argv[1]))
