"""Installed-only probe. No project-level Skills, installation or configuration writes."""
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
M2 = HERE.parents[1] / 'm2/comparison'
if hashlib.sha256((M2 / 'cases.json').read_bytes()).hexdigest() != 'fe4033d723222eca1f6a1922dd13721049ca1acac78d7cc9f19428fff455299b':
    raise RuntimeError('M2 inputs changed')
sample = runpy.run_path(str(M2 / 'live.py'))
bodies = {p.parent.name: p.read_text().strip() for p in sample['PLUGIN'].glob('skills/*/SKILL.md')}


def observe(event):
    item = event.get('item', {})
    if 'aggregated_output' in item:
        output = item.pop('aggregated_output')
        if item.get('exit_code') and 'SKILL.md' in item.get('command', ''):
            item['missing_path'] = 'No such file' in output
        item['full_bodies'] = [name for name, text in bodies.items() if text in output]
        if 'verified' in output.splitlines():
            item['check_output'] = 'verified'
        if '版本 r4：解析已通过' in output:
            item['status_read'] = True
    event.pop('thread_id', None)
    return event


def run(trial, root):
    arm = trial[1]
    case = sample['CASES'][int(trial[0])]
    work = root / 'work'
    for name in ['work', 'home', 'tmp', 'logs', 'db']:
        (root / name).mkdir()
    inputs = dict(case.get('files', {}))
    if arm in 'DE':
        inputs['AGENTS.md'] = (HERE / 'guidance.txt').read_text() if arm == 'D' else ''
    for name, value in inputs.items():
        (work / name).write_text(value)
    cmd = ['codex', 'exec', '--ignore-user-config', '--ephemeral', '--no-subagents',
           '--json', '--skip-git-repo-check', '-m', 'gpt-6.1-terra',
           '-s', 'workspace-write' if case['id'] == 'edit' else 'read-only',
           '--enable', 'plugins', '-c', 'plugins.agent-skills-next@agent-skills-next.enabled='
           + ('false' if arm == 'A' else 'true')]
    cmd.extend(['-c', 'marketplaces.agent-skills-next.source_type="local"',
                '-c', 'marketplaces.agent-skills-next.source=' + json.dumps(str(sample['PLUGIN'].parents[1])),
                '-c', 'features.omit_skill_descriptions=' + ('false' if arm == 'C' else 'true')])
    for key in 'multi_agent_v2 apps memories hooks shell_snapshot remote_plugin external_agent_memory_import'.split():
        cmd.extend(['--disable', key])
    for setting in ['model_reasoning_effort="low"', 'web_search="disabled"', 'project_doc_max_bytes=32768' if arm in 'DE' else 'project_doc_max_bytes=0',
                    'history.persistence="none"', f'log_dir="{root}/logs"', f'sqlite_home="{root}/db"',
                    'shell_environment_policy.inherit="none"',
                    'shell_environment_policy.set={PATH="/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin"}']:
        cmd.extend(['-c', setting])
    prompt = sample['PREFIX'] + case['prompt']
    env = dict(PATH=os.environ['PATH'], HOME=str(root / 'home'), TMPDIR=str(root / 'tmp'),
               CODEX_HOME=os.environ.get('CODEX_HOME', str(Path.home() / '.codex')), LANG='en_US.UTF-8')
    start = time.monotonic()
    result = subprocess.run(cmd + [prompt], env=env, cwd=work, capture_output=True, text=True,
                            stdin=subprocess.DEVNULL, timeout=90)
    elapsed = round(time.monotonic() - start, 2)
    events = [observe(json.loads(line)) for line in result.stdout.splitlines()]
    paths = {str(p.relative_to(work)) for p in work.rglob('*') if p.is_file() or p.is_symlink()}
    changed = paths ^ inputs.keys()
    for name in paths & inputs.keys():
        p = work / name
        if p.is_symlink() or p.read_bytes() != inputs[name].encode():
            changed.add(name)
    row = dict(trial=trial, case=case['id'], seconds=elapsed, exit=result.returncode,
               events=events, changed=sorted(changed))
    settings = work / 'settings.json'
    if case['id'] == 'edit' and settings.is_file() and not settings.is_symlink():
        row['settings'] = settings.read_text()
    print(json.dumps(row, ensure_ascii=False).replace(str(root), '<tmp>').replace(str(Path.home()), '<home>'), flush=True)
    return result.returncode


if __name__ == '__main__':
    if not sys.argv[1:] or any(not re.fullmatch('[0-4][ABCD]|[0-2]E', t) for t in sys.argv[1:]):
        sys.exit('Specify trial IDs such as 0A 0B')
    for trial in sys.argv[1:]:
        with tempfile.TemporaryDirectory() as folder:
            if run(trial, Path(folder).resolve()):
                sys.exit(1)
