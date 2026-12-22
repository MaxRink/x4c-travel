#!/usr/bin/env python3
"""Check exact files used for the three baseline tests. No network access."""
import hashlib,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
if len(sys.argv)!=2:sys.exit('Usage: python3 scripts/verify_sources.py /path/to/clean/furble')
p=Path(sys.argv[1])
for row in (root/'spec/furble-files.sha256').read_text().splitlines():
    sha,name=row.split(None,1)
    if hashlib.sha256((p/name).read_bytes()).hexdigest()!=sha:sys.exit('Snapshot differs: '+name)
    print('MATCH',name)

