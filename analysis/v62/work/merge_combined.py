"""Join the main text and the Supporting Information in one PDF in which every reference to an item of the other document is a link.
Both PDFs must be compiled with \\def\\combinedbuild{1}: a reference to the other document then carries the address xref:<label>.
All links are rewritten to explicit destinations (page and position), so that equal destination names in the two documents cannot collide.
usage: merge_combined.py main.pdf main.aux si.pdf si.aux out.pdf"""
import re, sys
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, DictionaryObject, NameObject, NullObject, FloatObject
mainpdf, mainaux, sipdf, siaux, out = sys.argv[1:6]
def anchors(aux):                                    # label -> name of the hyperref destination
    d = {}
    for line in open(aux, encoding="utf-8", errors="replace"):
        m = re.match(r"\\newlabel\{([^}]+)\}\{\{[^{}]*\}\{[^{}]*\}\{(?:[^{}]|\{[^{}]*\})*\}\{([^{}]*)\}", line)
        if m: d[m.group(1)] = m.group(2)
    return d
docs = [dict(r=PdfReader(mainpdf), a=anchors(mainaux), name="main"), dict(r=PdfReader(sipdf), a=anchors(siaux), name="SI")]
w = PdfWriter(); off = 0
for d in docs:
    d["off"] = off; d["dest"] = d["r"].named_destinations; d["n"] = len(d["r"].pages)
    for pg in d["r"].pages: w.add_page(pg)
    off += d["n"]
def explicit(d, name):
    de = d["dest"].get(name)
    if de is None: return None
    pn = d["r"].get_destination_page_number(de)
    if pn is None or pn < 0: return None
    left = de.left if de.left is not None else 0; top = de.top if de.top is not None else 792
    return ArrayObject([w.pages[d["off"] + pn].indirect_reference, NameObject("/XYZ"), FloatObject(float(left)), FloatObject(float(top)), NullObject()])
count = {"internal": 0, "cross": 0, "uri": 0, "unresolved": []}
for i, pg in enumerate(w.pages):
    d = docs[0] if i < docs[0]["n"] else docs[1]; other = docs[1] if d is docs[0] else docs[0]
    for ref in pg.get("/Annots") or []:
        an = ref.get_object()
        if an.get("/Subtype") != "/Link": continue
        act = an.get("/A"); act = act.get_object() if act is not None else None; target = None
        if act is not None and act.get("/S") == "/GoTo":
            dn = act.get("/D"); dn = dn.get_object() if hasattr(dn, "get_object") else dn
            if isinstance(dn, (str, bytes)): target = explicit(d, str(dn)); kind = "internal"
        elif act is not None and act.get("/S") == "/URI" and str(act.get("/URI")).startswith("xref:"):
            lab = str(act.get("/URI"))[5:]; anc = other["a"].get(lab); target = explicit(other, anc) if anc else None; kind = "cross"
            if target is None: count["unresolved"].append((d["name"], i + 1, lab))
        elif act is not None and act.get("/S") == "/URI": count["uri"] += 1; continue
        elif an.get("/Dest") is not None and isinstance(an["/Dest"], (str, bytes)): target = explicit(d, str(an["/Dest"])); kind = "internal"
        if target is None: continue
        an[NameObject("/A")] = DictionaryObject({NameObject("/S"): NameObject("/GoTo"), NameObject("/D"): target})
        if "/Dest" in an: del an["/Dest"]
        count[kind] += 1
w.add_outline_item("Main text", 0); w.add_outline_item("Supporting Information", docs[0]["n"])
w.add_metadata({"/Title": "IsoMPD: main text and Supporting Information"})
with open(out, "wb") as fh: w.write(fh)
print(f"pages: main {docs[0]['n']}, SI {docs[1]['n']} | links inside one document: {count['internal']} | links to the other document: {count['cross']} | web links: {count['uri']} | unresolved: {count['unresolved']}")
