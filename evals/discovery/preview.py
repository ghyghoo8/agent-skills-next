"""Inspect Codex prompt previews in a temporary install or with --installed. Never store the prompts."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
NAME = 'agent-skills-next'
PLUGIN = ROOT / 'plugins' / NAME


def preview(folder, home, label):
    flags = {
        'marketplaces.' + NAME + '.source_type': 'local',
        'marketplaces.' + NAME + '.source': str(ROOT),
        f'plugins.{NAME}@{NAME}.enabled': label != 'A',
        'features.omit_skill_descriptions': label != 'C',
        'project_doc_max_bytes': 32768 if label in 'DE' else 0,
        'web_search': 'disabled',
    }
    cmd = ['codex', '-m', 'gpt-6.1-terra', 'debug', 'prompt-input', '--enable', 'plugins']
    for feature in ('remote_plugin', 'apps', 'hooks', 'memories', 'multi_agent_v2'):
        cmd.extend(['--disable', feature])
    for key, value in flags.items():
        cmd.extend(['-c', f'{key}={json.dumps(value)}'])
    result = subprocess.run(cmd, cwd=folder, env=dict(os.environ, CODEX_HOME=str(home)),
                            stdin=subprocess.DEVNULL, text=True,
                            capture_output=True, timeout=60)
    if result.returncode:
        raise RuntimeError(f'prompt preview {label} failed ({result.returncode})')
    return '\n'.join(part['text'] for item in json.loads(result.stdout)
                     for part in item.get('content', []) if 'text' in part)


def check(folder, home):
    version = json.loads((PLUGIN / '.codex-plugin/plugin.json').read_text())['version']
    cache = home / 'plugins/cache' / NAME / NAME / version
    files = {p.parent.name: p for p in (PLUGIN / 'skills').glob('*/SKILL.md')}
    if not files:
        raise RuntimeError('no local skills')
    for key, p in files.items():
        if p.read_bytes() != (cache / 'skills' / key / 'SKILL.md').read_bytes():
            raise RuntimeError(f'cache mismatch: {key}')
    hint = (ROOT / 'AGENTS.md').read_text().strip()
    if not hint:
        raise RuntimeError('missing project guidance')
    for label in 'ABCDE':
        if label in 'DE':
            (folder / 'AGENTS.md').write_text(hint if label == 'D' else '')
        text = preview(folder, home, label)
        if (hint in text) != (label == 'D'):
            raise RuntimeError(f'{label}: unexpected project guidance')
        lines = [s for s in text.splitlines() if s.startswith('- ' + NAME + ':')]
        names = [s.split(':', 2)[1] for s in lines]
        visible = {key for key, p in files.items()
                   if any(re.search(r'^description: (.+)$', p.read_text(), re.M)[1] in s for s in lines)}
        print(label, 'names', len(names), 'descriptions', len(visible),
              'entry characters', sum(map(len, lines)), 'guide', hint in text)
        expected = sorted(files) if label != 'A' else []
        if sorted(names) != expected or sorted(visible) != (expected if label == 'C' else []):
            raise RuntimeError(f'{label}: unexpected model-visible inventory')
        if expected and str(cache / 'skills') not in text:
            raise RuntimeError(f'{label}: installed source not visible')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--installed', action='store_true', help='Check the current cache and override visibility for this preview only')
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve() / 'work'
        work.mkdir()
        home = Path(os.environ.get('CODEX_HOME', Path.home() / '.codex')).resolve()
        if not parser.parse_args().installed:
            home = work.parent / 'codex'
            home.mkdir()
            for args in (['marketplace', 'add', str(ROOT)], ['add', f'{NAME}@{NAME}']):
                subprocess.run(['codex', 'plugin', *args, '--json'], cwd=work, check=True,
                               env=dict(os.environ, CODEX_HOME=str(home)), timeout=45,
                               stdout=subprocess.DEVNULL)
        check(work, home)
