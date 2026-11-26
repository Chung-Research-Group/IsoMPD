"""Lists the annotations of a PDF (type, page, author, content, and the text under highlights). Usage: annots.py file.pdf out.json"""
import sys, json
import fitz
doc = fitz.open(sys.argv[1]); out = []
for pno, page in enumerate(doc, 1):
    for a in page.annots() or []:
        info = a.info; rect = a.rect; txt = ""
        if a.type[1] in ("Highlight", "Underline", "StrikeOut", "Squiggly"):
            v = a.vertices or []; parts = []
            for i in range(0, len(v), 4):
                q = fitz.Quad(v[i:i + 4]).rect; parts.append(page.get_textbox(q + (-1, 1, 1, -1)).strip())
            txt = " ".join(p for p in parts if p)
        else:
            txt = page.get_textbox(rect).strip()
        out.append(dict(page=pno, type=a.type[1], author=info.get("title", ""), content=info.get("content", ""), subject=info.get("subject", ""), text=" ".join(txt.split()), y=round(rect.y0, 1), irt=(a.irt_xref if hasattr(a, "irt_xref") else 0), date=info.get("modDate", "")))
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=0)
import collections
print("pages", len(doc), "annotations", len(out), dict(collections.Counter(o["type"] for o in out)), "authors", dict(collections.Counter(o["author"] for o in out)))
