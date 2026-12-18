import argparse

orders = [('Z', 'closed'), ('C', 'open'), ('A', 'closed'), ('B', 'open')]


def render(status, rows):
    print(status, *(key for key, _ in rows))


parser = argparse.ArgumentParser()
parser.add_argument('action', choices=['open', 'closed', 'clear', 'show'])
action = parser.parse_args().action
status = action if action in ('open', 'closed') else 'all'
render(status, orders)
