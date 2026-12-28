"""Optional public-source retrieval check; not legal-effect or eligibility verification."""

import hashlib
from urllib.request import urlopen

from energy_agents.business.pv_release import data_file

source = data_file('source')
with urlopen(source['text_url'], timeout=30) as response:
    body = response.read(10_000_001)
if len(body) > 10_000_000 or not body.startswith(b'%PDF-'):
    raise SystemExit('Unexpected or oversized parliamentary source')
actual = hashlib.sha256(body).hexdigest()
if actual != source['text_sha256']:
    raise SystemExit('Source changed: review it before updating the evidence version')
print('Verified PDF bytes:', actual)
print('This does not verify promulgation, legal effect, customer eligibility or EU approval.')
