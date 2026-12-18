"""Rebuild a prior M4 input under a new, empty path."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def copy_digest(root):
    values = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in root.rglob('*') if p.is_file()}
    return hashlib.sha256(json.dumps(values, sort_keys=True).encode()).hexdigest()


def rebuild(dest, version='0.3.0'):
    plugin = Path('plugins/agent-skills-next')
    if dest.is_relative_to(ROOT) or dest.exists():
        raise ValueError('Choose a fresh directory outside the repository')
    if version not in ('0.3.0', '0.3.1'):
        raise ValueError('Expected 0.3.1 or 0.3.0')
    if copy_digest(ROOT / plugin) != '06fd5b2aee4bc5e1d29a59a0e44331cd8185a76fc684e3a1c882402600153a6c':
        raise ValueError('0.3.2 snapshot changed')
    dest.mkdir(mode=0o700)
    shutil.copytree(ROOT / plugin, dest / plugin)
    shutil.copyfile(ROOT / 'AGENTS.md', dest / 'AGENTS.md')

    def restore(patch):
        subprocess.run(['git', 'apply', '--whitespace=nowarn', '-'],
                       input=patch.read_bytes(), cwd=dest, check=True,
                       env={'PATH': os.environ['PATH'], 'GIT_CEILING_DIRECTORIES': str(dest.parent),
                            'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': os.devnull})

    restore(HERE.parent / 'focus/previous.patch')
    pin = json.loads((HERE / 'comparison/candidate.json').read_text())
    if (copy_digest(dest / plugin) != pin['plugin'] or
            hashlib.sha256((dest / 'AGENTS.md').read_bytes()).hexdigest() != pin['guide']):
        raise ValueError('0.3.1 snapshot mismatch')
    print('0.3.1 package and guidance verified')
    if version == '0.3.1':
        return
    restore(HERE / 'previous.patch')
    if (copy_digest(dest / plugin) != 'f1db5a1dd6254e9e437aac21559d4b5c58b2d296dc265d9eaa316081f123af17' or
            hashlib.sha256((dest / 'AGENTS.md').read_bytes()).hexdigest() !=
            '764431402df21d36c4a96c155b246c585df173b5cf5a8e729b64ba65242b27ee'):
        raise ValueError('0.3.0 snapshot mismatch')
    print('0.3.0 package and guidance verified')


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3):
        sys.exit('Supply a fresh path and optionally 0.3.1 or 0.3.0 (default)')
    rebuild(Path(sys.argv[1]).resolve(), *sys.argv[2:])
