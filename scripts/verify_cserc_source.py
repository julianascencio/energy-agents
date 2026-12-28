"""Read-only byte verification; does not establish effectivity or interpret rules."""

import argparse
import hashlib
from pathlib import Path
from urllib.request import urlopen

from energy_agents.business.cserc_sizing import data_file

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--pdf', type=Path, help='Use a previously retrieved PDF without network')
args = parser.parse_args()
evidence = data_file('evidence')
if args.pdf:
    content = args.pdf.read_bytes()
else:
    with urlopen(evidence['source_url'], timeout=45) as response:
        content = response.read(5_000_001)
if len(content) > 5_000_000 or not content.startswith(b'%PDF'):
    raise SystemExit('Not a supported PDF response')
actual = hashlib.sha256(content).hexdigest()
if actual != evidence['sha256']:
    raise SystemExit('Source changed: retain old checkpoint and review new bytes')
print('Pinned PDF matches:', actual)
print('Gazette effectivity, interpretation and customer applicability remain unresolved.')
