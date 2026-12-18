"""Optional public-source hash check; changed bytes require human evidence review."""

import hashlib
import io
import urllib.request
import zipfile

from energy_agents.business.rtp_allocation import data_file

evidence = data_file("evidence")
with urllib.request.urlopen(evidence["download_url"], timeout=30) as response:
    archive = response.read(10_000_001)
if len(archive) > 10_000_000 or hashlib.sha256(archive).hexdigest() != evidence["zip_sha256"]:
    raise SystemExit("Archive changed or too large; retain prior snapshot pending review")
with zipfile.ZipFile(io.BytesIO(archive)) as zipped:
    member = zipped.getinfo(evidence["member"])
    if member.file_size > 5_000_000:
        raise SystemExit("Unexpected member size")
    content = zipped.read(member)
if hashlib.sha256(content).hexdigest() != evidence["member_sha256"]:
    raise SystemExit("Stipulation changed; evidence review required")
print("Official filed stipulation bytes match; final signed order remains unverified")
