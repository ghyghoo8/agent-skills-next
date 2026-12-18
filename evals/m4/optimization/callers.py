"""Validate old caller labels in disposable copies. Never write to either input."""
import asyncio
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rehearse import CALLERS, DISCOVER, NEW, OLD, ROOT, EXPECTED, stage_old, tree, require


def check(adr_rules, editor_rules):
    original = [p.read_bytes() for p in (adr_rules, editor_rules)]
    with TemporaryDirectory() as scratch:
        base = Path(scratch).resolve()
        home, state, work = (base / d for d in ('home', 'state', 'project'))
        for d in (home, state, work, base / 'tmp'):
            d.mkdir()
        env = dict(PATH=os.environ['PATH'], HOME=str(home), CODEX_HOME=str(state),
                   TMPDIR=str(base / 'tmp'))
        old_source = base / 'old'
        stage_old(old_source)
        # Keep all caller text local. Only the five exact identifiers may change.
        copies = [base / 'rules.md', base / 'editor.md']
        for path, data in zip(copies, original):
            path.write_bytes(data)
        for plugin, source in [(OLD, old_source), (NEW, ROOT)]:
            def cli(*args):
                subprocess.run(['codex', 'plugin', *args], env=env, cwd=work, timeout=40,
                               stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, check=True)

            require(tree(source / 'plugins' / plugin) == EXPECTED[plugin][2], 'source changed')
            cli('marketplace', 'add', str(source))
            cli('add', plugin + '@' + plugin)
            data = asyncio.run(asyncio.wait_for(DISCOVER(work, env), 30))
            require(not data.get('errors'), 'discovery failed')
            entries = {s['name']: Path(s['path']) for s in data['skills'] if s['enabled']}
            require(not any(k.startswith((NEW if plugin == OLD else OLD) + ':')
                            for k in entries), 'both versions active')
            for old, target in CALLERS.items():
                index = int(old != 'documentation-and-adrs')
                before = ('`' + ('' if index == 0 else '$') + old + '`').encode()
                key = plugin + ':' + (old if plugin == OLD else target)
                file = entries[key].resolve()
                require(file.is_relative_to(state) and file.read_bytes() ==
                        (source / 'plugins' / plugin / 'skills' / key.split(':')[1] / 'SKILL.md').read_bytes(),
                        'wrong installed skill')
                path = copies[index]
                data = path.read_bytes()
                require(data.count(before) == 1, 'unexpected caller count for ' + old)
                if plugin == NEW:
                    after = before.replace(old.encode(), key.encode())
                    path.write_bytes(data.replace(before, after))
                    require(path.read_bytes().count(after) == data.count(after) + 1, 'missing replacement')
                    if index == 0:
                        require((file.parent / 'references/adr.md').is_file(), 'missing lifecycle')
                    print(old, '->', key)
            cli('remove', plugin + '@' + plugin)
        for path, saved in zip(copies, original):
            migrated = path.read_bytes()
            for old in CALLERS:
                require(old.encode() not in migrated, 'old reference remains')
            path.write_bytes(saved)
            require(path.read_bytes() == saved, 'failed to restore caller')
    require([p.read_bytes() for p in (adr_rules, editor_rules)] == original, 'input drift')
    print('5 caller references resolved, 2 copies restored, original files unchanged')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('Supply paths to the existing ADR instructions and editor routing document.')
    check(*map(Path, sys.argv[1:]))
