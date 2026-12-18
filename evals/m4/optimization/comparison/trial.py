"""M4 follow-up. Reuse the frozen CLI runner with scoped fixture and policy overrides."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
M4 = HERE.parents[1]
sys.path.insert(0, str(M4 / 'comparison'))
import pair

EXPECTED = json.loads((M4 / 'comparison/snapshots.json').read_text())
ORIGINAL_ROOT = pair.ROOT
ORIGINAL = pair.prepare
EXEC = subprocess.run


def digest(tree):
    return hashlib.sha256(json.dumps(pair.hashes(tree), sort_keys=True).encode()).hexdigest()


if 'M4_CANDIDATE_031' in os.environ:
    restored = Path(os.environ['M4_CANDIDATE_031']).resolve()
    pin = json.loads((HERE / 'candidate.json').read_text())
    plugin = restored / 'plugins/agent-skills-next'
    if (digest(plugin) != pin['plugin'] or
            hashlib.sha256((restored/'AGENTS.md').read_bytes()).hexdigest() != pin['guide']):
        raise RuntimeError('0.3.1 package or guidance drift')
    pair.ROOT = restored


def prepare(task, arm, work):
    if arm == 'A':
        with patch.object(pair, 'ROOT', ORIGINAL_ROOT):
            version = ORIGINAL(task, arm, work)
    elif arm == 'P':
        baseline = Path(os.environ['M4_BASELINE']).resolve()
        with patch.object(pair, 'ROOT', baseline):
            version = ORIGINAL(task, 'B', work)
        if digest(baseline / 'plugins/agent-skills-next') != 'f1db5a1dd6254e9e437aac21559d4b5c58b2d296dc265d9eaa316081f123af17':
            raise RuntimeError('0.3.0 package drift')
        if hashlib.sha256((work/'AGENTS.md').read_bytes()).hexdigest() != '764431402df21d36c4a96c155b246c585df173b5cf5a8e729b64ba65242b27ee':
            raise RuntimeError('0.3.0 guidance drift')
    else:
        pair.materialize(pair.TASKS[task], work)
        source = pair.ROOT / 'plugins/agent-skills-next'
        version = json.loads((source/'.codex-plugin/plugin.json').read_text())['version']
        if version != '0.3.1':
            raise RuntimeError('unexpected candidate')
        for name in ('skills', 'references'):
            if (source/name).is_dir():
                shutil.copytree(source/name, work/'.agents'/name)
                if digest(source/name) != digest(work/'.agents'/name):
                    raise RuntimeError('candidate copy differs')
        shutil.copyfile(pair.ROOT/'AGENTS.md', work/'AGENTS.md')
    if arm in ('A','P') and digest(work) != EXPECTED[task + ('A' if arm=='A' else 'B')]:
        raise RuntimeError('M4 initial tree mismatch')
    return version


def invoke(task, arm):
    def execute(argv, **kwargs):
        if argv[:2] == ['codex', 'exec'] and task == 'checks':
            argv[argv.index('-s')+1] = 'workspace-write'
            argv[-1:] = ['-c', 'shell_environment_policy.set={PYTHONDONTWRITEBYTECODE="1"}', argv[-1]]
        return EXEC(argv, **kwargs)

    with tempfile.TemporaryDirectory() as folder, patch.object(pair, 'prepare', prepare), patch.object(subprocess, 'run', execute):
        return pair.trial(task, arm, Path(folder).resolve())


if __name__ == '__main__':
    task, arm = sys.argv[1:]
    if task not in pair.TASKS or arm not in ('A','P','B') or (arm=='P' and task not in ('checks','review')):
        sys.exit('Use A/B for M4 tasks or P for checks and review')
    sys.exit(invoke(task,arm))
