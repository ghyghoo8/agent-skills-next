"""Final three preselected read-only cases. Change the temporary guidance paragraph only."""
import sys

import run

if __name__ == '__main__':
    if sys.argv[1:] not in (['contract'], ['signals'], ['plan']):
        sys.exit('Specify contract, signals or plan')
    original = run.paired.run

    def guided(trial, root):
        run.paired.HERE = run.HERE / 'final'
        return original(trial, root)

    run.paired.run = guided
    sys.exit(run.run(sys.argv[1] + 'B'))
