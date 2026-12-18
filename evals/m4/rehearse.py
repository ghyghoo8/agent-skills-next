"""Offline A -> B -> restored A rehearsal. Uses a disposable Codex home. No model turns."""
import asyncio
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[2]
DISCOVER = runpy.run_path(str(ROOT / 'evals/m1/discovery.py'))['discover']
OLD, NEW = 'my-agent-skills', 'agent-skills-next'
PIN = 'a586e5795d3b8b97ca257b95220651565c57506e'
TASK = '57d90c8b288b6d87787e6451f24af6e095ef4488'
MARKET = '.agents/plugins/marketplace.json'
EXPECTED = {
    OLD: ('6.4.1', 27, '5b89c3f3cb40e5cd9cd882de88d0fc1a63a503f2834027cda00e032370c7dc0f'),
    NEW: ('0.3.2', 18, '06fd5b2aee4bc5e1d29a59a0e44331cd8185a76fc684e3a1c882402600153a6c'),
}


# Structural replacement candidates. Existence does not establish semantic parity.
CALLERS = {
    "documentation-and-adrs": "document",
    "frontend-ui-engineering": "frontend-engineering",
    "browser-testing-with-devtools": "verify-behavior",
    "test-driven-development": "verify-behavior",
    "performance-optimization": "optimize",
}


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def tree(path):
    files = {}
    for p in path.rglob('*'):
        require(not p.is_symlink(), 'unexpected symlink')
        if p.is_file():
            files[p.relative_to(path).as_posix()] = digest(p.read_bytes())
    return digest(json.dumps(files, sort_keys=True).encode())


def git(repo, *args):
    return subprocess.check_output(['git', '--no-optional-locks', '-C', str(ROOT.parent / repo),
                                    *args], timeout=15)


def stage_old(destination):
    # Reconstruct from the pinned objects, even if the working checkout has moved.
    paths = git(OLD, 'ls-tree', '-rz', '--name-only', PIN, '--', MARKET, 'plugins/' + OLD)
    for name in paths.decode().strip('\0').split('\0'):
        target = destination / name
        require(target.resolve().is_relative_to(destination), 'unexpected archive path')
        target.parent.mkdir(exist_ok=True, parents=True)
        target.write_bytes(git(OLD, 'show', PIN + ':' + name))
    require(tree(destination / 'plugins' / OLD) == EXPECTED[OLD][2], 'recovery input changed')


def check_version_task(work, env):
    # Run only the reviewed Node script and five manifests from the public commit.
    script = 'scripts/validate-versions.js'
    paths = ['plugin.json', '.codex-plugin/plugin.json', '.claude-plugin/plugin.json',
             '.claude-plugin/marketplace.json', MARKET]
    for name in paths + [script]:
        path = work / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(git('agent-skills', 'show', TASK + ':' + name))
    require(digest((work / script).read_bytes()) ==
            'dc1d849aeb835136997693edba67d4770a659eefadedbe5a391f1bd89062dd6b', 'script mismatch')

    def run():
        return subprocess.run(['node', script], cwd=work, env=env, capture_output=True,
                              text=True, timeout=10)

    before = tree(work)
    result = run()
    require(result.returncode == 0 and result.stdout.strip() ==
            'All plugin manifests use version 0.6.19.' and tree(work) == before, 'version check')
    for name in paths:
        file = work / name
        original = file.read_bytes()
        try:
            file.write_bytes(original.replace(b'0.6.19', b'0.6.18', 1))
            bad = run()
            reason = ('has version 0.6.19; expected 0.6.18' if name == 'plugin.json'
                      else name + ' has version 0.6.18; expected 0.6.19')
            require(bad.returncode != 0 and reason in bad.stderr,
                    'missed stale manifest: ' + name)
        finally:
            file.write_bytes(original)
    require(tree(work) == before, 'sample changed')
    return result.stdout.strip()


def rehearse(tmp):
    home, state, project = tmp / 'user', tmp / 'codex', tmp / 'project'
    for p in (home, state, project, tmp / 'tmp'):
        p.mkdir()
    env = dict(PATH=os.environ['PATH'], HOME=str(home), CODEX_HOME=str(state),
               TMPDIR=str(tmp / 'tmp'), LANG='en_US.UTF-8')
    config = state / 'config.toml'
    config.write_text('project_doc_max_bytes = 32768\n')
    source = tmp / 'restore-source'
    stage_old(source)
    sources = {OLD: source, NEW: ROOT}
    guide = project / 'AGENTS.md'
    original = 'Preserve existing project instructions.\n'
    guide.write_text(original)
    guidance = (ROOT / 'AGENTS.md').read_text()
    require(digest(guidance.encode()) ==
            '571789bc007193bda9700e0c44bc38624bca794bb8b6bbef96fd51e4c09507ce', 'guide drift')

    def cli(*args):
        return subprocess.check_output(['codex', *args], cwd=project, env=env,
                                       text=True, stdin=subprocess.DEVNULL, timeout=45)

    def inventory(allow_plugin=False):
        d = asyncio.run(asyncio.wait_for(DISCOVER(project, env), 30))
        require(not d.get('errors'), 'skills/list reported errors')
        visible = [s for s in d['skills'] if s['enabled']]
        ours = [s for s in visible if s['name'].partition(':')[0] in EXPECTED]
        unrelated = sorted(s['name'] for s in visible if s not in ours)
        if not allow_plugin:
            require(not ours, 'old or new plugin visible between installs')
        return ours, unrelated

    print(cli('--version').strip())
    _, baseline = inventory()
    saved = None
    for label, name in [('A', OLD), ('B', NEW), ('R', OLD)]:
        version, count, checksum = EXPECTED[name]
        require(tree(sources[name] / 'plugins' / name) == checksum, 'source drift')
        cli('plugin', 'marketplace', 'add', str(sources[name]), '--json')
        add = json.loads(cli('plugin', 'add', name + '@' + name, '--json'))
        cache = Path(add['installedPath']).resolve()
        require(cache.is_relative_to(state) and add['version'] == version and
                add['pluginId'] == name + '@' + name and tree(cache) == checksum, 'bad install')
        guide.write_text(original + (guidance if name == NEW else ''))
        items, others = inventory(allow_plugin=True)
        names = [s['name'] for s in items]
        target = {name + ':' + p.parent.name for p in (cache / 'skills').glob('*/SKILL.md')}
        require(len(names) == count and set(names) == target and others == baseline, 'discovery')
        for s in items:
            expected = cache / 'skills' / s['name'].split(':')[1] / 'SKILL.md'
            require(Path(s['path']).resolve() == expected, 'wrong provider')
        ids = {n.split(':')[1] for n in names}
        old_matches = sorted(ids.intersection(CALLERS))
        require(len(old_matches) == (len(CALLERS) if name == OLD else 0), 'old caller mismatch')
        if name == NEW:
            require(set(CALLERS.values()) <= ids, 'missing replacement candidate')
        raw = json.loads(cli('debug', 'prompt-input', '--disable', 'remote_plugin', 'Check version'))
        text = '\n'.join(c['text'] for msg in raw for c in msg.get('content', []) if 'text' in c)
        lines = [s for s in text.splitlines() if s.startswith(('- ' + OLD + ':', '- ' + NEW + ':'))]
        require(sorted(s[2:].split(': ', 1)[0] for s in lines) == sorted(names), 'prompt mismatch')
        require(original.strip() in text and (guidance.strip() in text) == (name == NEW), 'guide')
        with tempfile.TemporaryDirectory(dir=tmp) as task:
            outcome = check_version_task(Path(task), env)
        snapshot = (tomllib.loads(config.read_text()), guide.read_bytes(), sorted(names),
                    tree(cache), outcome)
        if label == 'A':
            saved = snapshot
        print(label, name, version, count, 'entries', sum(map(len, lines)), 'characters',
              'old caller labels:', len(old_matches), outcome, 'rejected 5/5 stale versions')
        if label == 'R':
            require(saved == snapshot, 'rollback differs from original')
            print('restored settings, project instructions, package digest, skills and task')
            return

        cli('plugin', 'remove', name + '@' + name, '--json')
        cli('plugin', 'marketplace', 'remove', name, '--json')
        require(not cache.exists() and inventory()[1] == baseline, 'incomplete uninstall')
        if label == 'B':
            # Reject a deliberately inconsistent rollback target before trusting it.
            probe = source / 'plugins' / OLD / '.codex-plugin/plugin.json'
            probe.write_bytes(probe.read_bytes() + b' ')
            require(tree(source / 'plugins' / OLD) != EXPECTED[OLD][2], 'tamper went unnoticed')
            # Discard the staged marketplace. Recovery must work from Git alone.
            source.rename(tmp / 'offline')
            stage_old(source)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as directory:
        rehearse(Path(directory).resolve())
