import argparse
from pathlib import Path

orders = [('Z', 'closed'), ('C', 'open'), ('A', 'closed'), ('B', 'open')]


def render(status, rows):
    print(status, *(key for key, _ in rows))


parser = argparse.ArgumentParser()
parser.add_argument('action', choices=['open', 'closed', 'clear', 'show'])
action = parser.parse_args().action
saved = Path('.order-status')
if action == 'clear':
    saved.unlink(missing_ok=True)
elif action != 'show':
    saved.write_text(action)
status = saved.read_text() if saved.exists() else 'all'
render(status, [row for row in orders if status == 'all' or row[1] == status])
