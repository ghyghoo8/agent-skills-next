"""Check discovery from an isolated local install. No model turns are started."""
import asyncio
import json
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
NAME = 'agent-skills-next'
PLUGIN = ROOT / 'plugins' / NAME
M1 = {'build-change', 'diagnose', 'review-change', 'verify-behavior'}
M2 = M1 | {'evaluate-options', 'scope-and-complexity-review', 'plan-work'}
EXPECTED = M2 | {
    'define-outcome', 'investigate', 'system-design', 'document',
    'frontend-engineering', 'security-engineering', 'observability', 'optimize',
    'migrate', 'git-workflow', 'release',
}


def check(tmp):
    home = tmp / 'home'
    codex = tmp / 'codex'
    home.mkdir()
    codex.mkdir()
    env = dict(HOME=str(home), CODEX_HOME=str(codex), PATH=os.environ['PATH'],
               **{k: os.environ[k] for k in ('TMPDIR', 'LANG', 'SYSTEMROOT') if k in os.environ})

    def cli(*args):
        return subprocess.run(['codex', *args], cwd=home, env=env, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, text=True, timeout=45, check=True).stdout

    print(cli('--version').strip())
    # Same empty workspace and isolated settings, with a fresh process for each arm.
    baseline = asyncio.run(asyncio.wait_for(discover(home, env), timeout=30))
    if baseline.get('errors') or any(s['name'].startswith(NAME + ':') for s in baseline['skills']):
        raise RuntimeError('unexpected baseline discovery result')
    print('baseline: 0 plugin entries')
    cli('plugin', 'marketplace', 'add', str(ROOT), '--json')
    info = json.loads(cli('plugin', 'add', f'{NAME}@{NAME}', '--json'))
    cache = Path(info['installedPath']).resolve()
    if not cache.is_relative_to(codex) or cache == PLUGIN.resolve():
        raise RuntimeError('expected a private plugin installation')
    manifest = json.loads((PLUGIN / '.codex-plugin/plugin.json').read_text())
    if info['version'] != manifest['version'] or info['pluginId'] != f'{NAME}@{NAME}':
        raise RuntimeError('unexpected plugin identity')
    print(info['pluginId'], info['version'])
    files = {p.relative_to(PLUGIN) for p in PLUGIN.rglob('*') if p.is_file()}
    expected = {Path('skills', name, 'SKILL.md') for name in EXPECTED}
    expected.update([Path('.codex-plugin/plugin.json'), Path('THIRD_PARTY_NOTICES.md'),
                     Path('skills/document/references/adr.md')])
    if files != expected:
        raise RuntimeError(f'unexpected plugin payload: {files ^ expected}')
    for path in files:
        if (PLUGIN / path).read_bytes() != (cache / path).read_bytes():
            raise RuntimeError(f'installed copy differs at {path}')

    result = asyncio.run(asyncio.wait_for(discover(home, env), timeout=30))
    if result.get('errors'):
        raise RuntimeError(result['errors'])
    def others(data):
        return {(s['name'], s['description']) for s in data['skills']
                if s['enabled'] and not s['name'].startswith(NAME + ':')}
    if others(baseline) != others(result):
        raise RuntimeError('unrelated skill inventory changed')
    seen = set()
    total = 0
    words = 0
    for skill in result['skills']:
        prefix, _, name = skill['name'].partition(':')
        if prefix != NAME:
            continue
        source = cache / 'skills' / name / 'SKILL.md'
        if not skill['enabled'] or Path(skill['path']).resolve() != source or name in seen:
            raise RuntimeError(skill)
        seen.add(name)
        total += len(name) + len(skill['description'])
        count = len(source.read_text().split())
        words += count
        print(name, count, 'words including metadata')
    if seen != EXPECTED or total > 4500:
        raise RuntimeError((seen, total))
    print('enabled', len(seen), 'raw discovery characters', total, 'words', words)


async def discover(home, env):
    proc = await asyncio.create_subprocess_exec(
        'codex', 'app-server', cwd=home, env=env,
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, limit=2**20)

    async def send(method, params, request_id=None):
        msg = dict(method=method, params=params)
        if request_id is not None:
            msg['id'] = request_id
        proc.stdin.write((json.dumps(msg) + '\n').encode())
        await proc.stdin.drain()
        if request_id is None:
            return
        async for line in proc.stdout:
            reply = json.loads(line)
            if reply.get('id') == request_id:
                if 'error' in reply:
                    raise RuntimeError(reply['error'])
                return reply['result']
        raise RuntimeError(f'no response to {method}')

    try:
        await send('initialize', {'clientInfo': {'name': 'skills-next-check', 'version': '1'}}, 1)
        await send('initialized', {})
        result = await send('skills/list', {'cwds': [str(home)], 'forceReload': True}, 2)
        return result['data'][0]
    finally:
        proc.stdin.close()
        try:
            await asyncio.wait_for(proc.wait(), 5)
        except asyncio.TimeoutError:
            proc.kill()
            await proc.wait()
            raise


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        check(Path(tmp).resolve())
