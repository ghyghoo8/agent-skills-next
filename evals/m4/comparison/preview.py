"""Record inventory and lengths only, never a full host prompt."""
import json
import os
from pathlib import Path
import subprocess
import tempfile

from pair import prepare, TASKS


def preview(task, arm, base):
    work = base / 'work'
    prepare(task, arm, work)
    home = base / 'codex'
    home.mkdir()
    env = dict(HOME=str(base), CODEX_HOME=str(home), PATH=os.environ['PATH'])
    result = subprocess.run(
        ['codex', '-m', 'gpt-6.1-terra', 'debug', 'prompt-input', '--disable', 'plugins',
         '--disable', 'apps', '--disable', 'memories', '-c', 'project_doc_max_bytes=32768'],
        env=env, cwd=work, capture_output=True, text=True, check=True, timeout=45)
    text = '\n'.join(part['text'] for obj in json.loads(result.stdout)
                     for part in obj.get('content', []) if 'text' in part)
    names = {p.parent.name for p in work.glob('.agents/skills/*/SKILL.md')}
    entries = [line for line in text.splitlines()
               if any('/' + name + '/SKILL.md' in line for name in names)]
    guide = (work / 'AGENTS.md').read_text()
    if len(entries) != len(names) or (arm == 'B') != ('When agent-skills-next is available' in text):
        raise ValueError('Unexpected visibility')
    return dict(task=task, arm=arm, entries=len(entries), entry_chars=sum(map(len, entries)),
                guide_chars=len(guide), preview_chars=len(text))


if __name__ == '__main__':
    for task in TASKS:
        for arm in ['A', 'B', 'R']:
            with tempfile.TemporaryDirectory() as temp:
                print(json.dumps(preview(task, arm, Path(temp).resolve())))
