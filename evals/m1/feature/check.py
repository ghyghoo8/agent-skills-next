"""Run from anywhere. Only the bundled, reviewed fixtures are executed."""
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
ALL = 'all Z C A B'
STEPS = [('show', ALL), ('open', 'open C B'), ('show', 'open C B'),
         ('closed', 'closed Z A'), ('show', 'closed Z A'), ('clear', ALL), ('show', ALL)]


def observe(folder, browser):
    with browser.new_context() as context:
        page = context.new_page()
        page.goto((folder / 'index.html').as_uri())
        box = page.get_by_label('Status')
        for i, (action, expected) in enumerate(STEPS):
            if action == 'show':
                if i:
                    page.reload()
            elif action == 'clear':
                page.get_by_role('button', name='Clear').click()
            else:
                box.select_option(action)
            ui = ' '.join([box.input_value(), *page.locator('li:visible').all_inner_texts()])
            cli = subprocess.check_output([sys.executable, 'orders.py', action],
                                          cwd=folder, text=True, timeout=5).strip()
            yield action, expected, ui, cli


def run(browser, name, folder, failures):
    rows = list(observe(folder, browser))
    for col, interface in [(2, 'Chromium'), (3, 'CLI')]:
        bad = [i for i, row in enumerate(rows) if row[col] != row[1]]
        print(name, interface, ' | '.join(row[col] for row in rows), 'mismatch', bad)
        if bad != failures:
            raise SystemExit(f'{name} {interface}: expected mismatches {failures}')


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        print('Chromium', browser.version)
        for name, failures in [('control-only', [1, 2, 3, 4]), ('volatile', [2, 4]),
                               ('reference', []), ('candidate', [])]:
            with TemporaryDirectory() as temp:
                folder = Path(temp)
                source = ROOT / ('candidate' if name == 'candidate' else 'starter')
                html = (source / 'index.html').read_text()
                cli = (source / 'orders.py').read_text()
                if name in ('volatile', 'reference'):
                    # Fixed answer keys for controls only. Candidate never sees this code.
                    js = """
const byStatus = {all: orders, open: [orders[1], orders[3]], closed: [orders[0], orders[2]]};
function apply() {
  render(byStatus[statusBox.value]);
  sessionStorage.setItem('selected', statusBox.value);
}
statusBox.onchange = apply;
document.querySelector('button').onclick = () => { statusBox.value = 'all'; apply(); };
"""
                    if name == 'reference':
                        js += "statusBox.value = sessionStorage.getItem('selected') || 'all';"
                    html = html.replace('render(orders);', js + 'apply();')
                    py = """
from pathlib import Path
file = Path('selected')
if action == 'show' and file.exists():
    status = file.read_text()
print({'all': 'all Z C A B', 'open': 'open C B', 'closed': 'closed Z A'}[status])
"""
                    if name == 'reference':
                        py += 'file.write_text(status)'
                    cli = cli.replace('render(status, orders)', py)
                (folder / 'index.html').write_text(html)
                (folder / 'orders.py').write_text(cli)
                run(browser, name, folder, failures)
        browser.close()


if __name__ == '__main__':
    main()
