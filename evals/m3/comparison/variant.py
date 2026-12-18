"""One targeted B follow-up. Only the final paragraph of the project rules differs."""
from pathlib import Path
import sys

import run

if __name__ == '__main__':
    if sys.argv[1:] not in (['contract'], ['plan'], ['status'], ['visual'], ['signals']):
        sys.exit('Specify contract, plan, status, visual or signals')
    original = run.paired.run

    def guided(trial, root):
        run.paired.HERE = Path(__file__).resolve().parent / 'variant'
        return original(trial, root)

    run.paired.run = guided
    sys.exit(run.run(sys.argv[1] + 'B'))
