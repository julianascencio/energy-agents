"""Optional public retrieval: verify source bytes and packaged subset; no credentials."""

import csv
import hashlib
import io
import urllib.request

from energy_agents.business.availability import data_file

for name, checksum in data_file("evidence")["files"].items():
    url = f"https://zenodo.org/api/records/22077639/files/{name}/content"
    with urllib.request.urlopen(url, timeout=60) as response:
        raw = response.read(5000000)
    if "md5:" + hashlib.md5(raw).hexdigest() != checksum:
        raise ValueError(f"Source changed: {name}; review before updating fixtures")
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter=";"))
    if name == "kpis_tech_ALL.csv":
        for expected in data_file("benchmarks"):
            matches = [
                r
                for r in rows
                if r["country"] == expected["country"]
                and r["plant_tech"] == "CCGT"
                and r["period_key"] == "ALL"
            ]
            if len(matches) != 1 or any(matches[0][k] != v for k, v in expected.items()):
                raise ValueError("Packaged benchmark differs from source")
    else:
        definition = next(r for r in rows if r["name "].strip() == "RR_fo_h")
        if definition["unit or format"] != "h^-1":
            raise ValueError("Repair-rate unit changed")
    print(name, checksum, "verified")
