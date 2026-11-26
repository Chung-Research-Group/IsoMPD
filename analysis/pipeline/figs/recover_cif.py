"""Recover the text of a CIF returned by a connector call from the session transcripts (exact text, no retyping)."""
import json, sys, glob, os
needle = sys.argv[1]; out = sys.argv[2]; found = None
def walk(o):
    if isinstance(o, dict):
        for v in o.values(): yield from walk(v)
    elif isinstance(o, list):
        for v in o: yield from walk(v)
    elif isinstance(o, str): yield o
files = sorted(glob.glob('/root/.claude/projects/**/*.jsonl', recursive=True), key=os.path.getmtime, reverse=True)
for f in files:
    try:
        for line in open(f, errors='replace'):
            if needle not in line: continue
            try: rec = json.loads(line)
            except Exception: continue
            for s in walk(rec):
                if needle in s and '"text"' in s:
                    try: d = json.loads(s)
                    except Exception: continue
                    if isinstance(d, dict) and isinstance(d.get('text'), str) and needle in d['text']: found = d['text']; break
            if found: break
    except Exception: pass
    if found: print('source transcript:', os.path.basename(f)); break
if not found: sys.exit('not found')
open(out, 'w').write(found); print('written', out, len(found.encode()), 'bytes')
