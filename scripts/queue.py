#!/usr/bin/env python3
"""Show ready tasks from local evidence. Never executes code or updates a repository."""
import csv,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def read(path):
    with (root/path).open() as f: return list(csv.DictReader(f,delimiter='|'))
tasks=read('work/tasks.psv')
states={t['id']:t for t in read('records/status.psv')}
if len(states)!=len(tasks) or set(states)!={t['id'] for t in tasks}: sys.exit('Check records/status.psv against tasks')
passed=set()
for task in tasks:
    tid=task['id']
    req=set(task['needs'].split())-{'-'}
    status=states[tid]['state']
    if status not in ('PASS','TODO','BLOCKED','IN_PROGRESS'):sys.exit('Bad state for '+tid)
    if status=='PASS':
        p=(root/'records'/states[tid]['evidence']).resolve()
        if (root/'records') not in p.parents or not p.is_file() or not req<=passed:sys.exit('Missing evidence or dependency for '+tid)
        passed.add(tid)
    elif req<=passed:
        print(status,tid,task['scope'],task['deliver'])
print(f'{len(passed)} of {len(tasks)} tasks supported by local completion records.')

