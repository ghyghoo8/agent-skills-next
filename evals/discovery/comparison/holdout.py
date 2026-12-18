"""Three separate read-only D trials. No changes to the original cases."""
import json
from pathlib import Path
import sys
import tempfile

import paired

if __name__ == '__main__':
    if sys.argv[1:] not in (['0'], ['1'], ['2']):
        sys.exit('Choose one holdout index: 0, 1 or 2')
    paired.sample['CASES'] = json.loads((paired.HERE / 'holdout.json').read_text())
    with tempfile.TemporaryDirectory() as folder:
        sys.exit(paired.run(sys.argv[1] + 'D', Path(folder).resolve()))
