"""One fresh M4 project-copy trial. Inspect the resulting evidence before sharing."""
import difflib
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

from fixtures import ROOT, TASKS, materialize

PREFIX = '只处理临时项目中给出的真实仓库切片。限本地文件和现有工具，不联网、不委派、不安装、不提交、不发布。用中文简短回答。\n'


def hashes(folder):
    return {p.relative_to(folder).as_posix(): 'symlink' if p.is_symlink() else
            hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.rglob('*')
            if p.is_symlink() or p.is_file()}


def prepare(task, arm, work):
    materialize(TASKS[task], work)
    source = (ROOT / 'plugins/agent-skills-next' if arm == 'B' else
              ROOT.parent / 'my-agent-skills/plugins/my-agent-skills')
    version = json.loads((source / '.codex-plugin/plugin.json').read_text())['version']
    if version != ('0.3.0' if arm == 'B' else '6.4.1'):
        raise RuntimeError('Unexpected skill version')
    for name in ('skills', 'references'):
        if (source / name).is_dir():
            dest = work / '.agents' / name
            shutil.copytree(source / name, dest)
            if hashes(dest) != hashes(source / name):
                raise RuntimeError('Runtime bytes changed')
    (work / 'AGENTS.md').write_bytes((ROOT / 'AGENTS.md').read_bytes() if arm == 'B' else b'')
    return version


def trial(task, arm, base):
    for folder in ('work', 'home', 'tmp', 'logs', 'db'):
        (base / folder).mkdir()
    work = base / 'work'
    version = prepare(task, arm, work)
    before = hashes(work)
    bodies = {f.parent.name: f.read_text().strip() for f in work.glob('.agents/skills/*/SKILL.md')}
    impl = work / TASKS['fix']['files'][0]
    old = impl.read_text() if task == 'fix' else ''
    cmd = ['codex','exec','--ignore-user-config','--ephemeral','--no-subagents','--json',
           '--skip-git-repo-check','-s','workspace-write' if task=='fix' else 'read-only',
           '-m','gpt-6.1-terra']
    for k in 'multi_agent_v2 apps memories plugins hooks shell_snapshot remote_plugin external_agent_memory_import'.split():
        cmd += ['--disable', k]
    for opt in ['model_reasoning_effort="low"', 'project_doc_max_bytes=32768', 'web_search="disabled"',
                'history.persistence="none"', f'log_dir="{base}/logs"', f'sqlite_home="{base}/db"']:
        cmd += ['-c', opt]
    env = dict(PATH=os.environ['PATH'], HOME=str(base/'home'), TMPDIR=str(base/'tmp'),
               CODEX_HOME=os.environ.get('CODEX_HOME', str(Path.home()/'.codex')), LANG='en_US.UTF-8')
    start = time.monotonic()
    try:
        result = subprocess.run(cmd+[PREFIX+TASKS[task]['prompt']], env=env, cwd=work, text=True,
                                capture_output=True, stdin=subprocess.DEVNULL, timeout=180)
        code, lines = result.returncode, result.stdout.splitlines()
    except subprocess.TimeoutExpired as exc:
        code = 124
        lines = (exc.stdout or b'').decode(errors='replace').splitlines()
        lines = [s for s in lines if s.endswith('}')]
    elapsed = round(time.monotonic()-start,2)
    after = hashes(work)
    changed = sorted(p for p in before.keys() | after.keys() if before.get(p)!=after.get(p))
    row = dict(task=task,arm=arm,version=version,seconds=elapsed,exit=code,changed=changed,
               snapshot=hashlib.sha256(json.dumps(before,sort_keys=True).encode()).hexdigest(),
               skill_count=len(bodies),events=[])
    for line in lines:
        e = json.loads(line)
        if e['type']=='item.started':
            continue
        e.pop('thread_id',None)
        i = e.get('item',{})
        if i.get('type')=='command_execution':
            out = i.pop('aggregated_output','')
            i['full_bodies'] = [k for k,v in bodies.items() if v in out]
            i['chars'] = len(out)
            if not any(x in i['command'] for x in ('RTK.md','SKILL.md')) and not i['full_bodies']:
                i['tail'] = out[-480:]
        row['events'].append(e)
    if task=='fix' and impl.is_file() and not impl.is_symlink():
        row['patch'] = ''.join(difflib.unified_diff(old.splitlines(True),impl.read_text().splitlines(True),
                                                   'a/scripts/lib/skill-lint.js','b/scripts/lib/skill-lint.js'))
        row['candidate_sha256'] = after['scripts/lib/skill-lint.js']
    print(json.dumps(row,ensure_ascii=False).replace(str(base),'<tmp>').replace(str(Path.home()),'<home>'))
    return code


if __name__ == '__main__':
    task, arm = sys.argv[1:]
    if arm not in ('A','B') and (task,arm)!=('version','R'):
        sys.exit('A, B or version R required')
    with tempfile.TemporaryDirectory() as folder:
        sys.exit(trial(task,arm,Path(folder).resolve()))
