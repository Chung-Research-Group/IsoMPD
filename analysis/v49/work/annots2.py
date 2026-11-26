"""Lists the highlight annotations of a PDF with their comments and the highlighted text (pypdf for the annotations, pdftotext for the text under each quadrilateral).
Usage: annots2.py file.pdf out.json"""
import sys, json, subprocess, pypdf
r = pypdf.PdfReader(sys.argv[1]); out = []
for pno, p in enumerate(r.pages, 1):
    H = float(p.mediabox.height)
    for a in (p.get("/Annots") or []):
        o = a.get_object()
        if str(o.get("/Subtype")) != "/Highlight": continue
        q = [float(x) for x in o.get("/QuadPoints", [])]; parts = []
        for i in range(0, len(q), 8):
            xs, ys = q[i:i + 8:2], q[i + 1:i + 8:2]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
            t = subprocess.run(["pdftotext", "-f", str(pno), "-l", str(pno), "-x", str(int(x0 - 1)), "-y", str(int(H - y1 + 1)), "-W", str(int(x1 - x0 + 3)), "-H", str(int(y1 - y0 - 1)), sys.argv[1], "-"], capture_output=True, text=True).stdout
            parts.append(" ".join(t.split()))
        out.append(dict(page=pno, author=str(o.get("/T", "")), comment=str(o.get("/Contents", "")), text=" ".join(x for x in parts if x), ytop=round(H - max(q[1::2]), 1) if q else 0, date=str(o.get("/M", ""))[:16]))
out.sort(key=lambda d: (d["page"], d["ytop"]))
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1); print("highlights", len(out), "| with a comment", sum(bool(d["comment"].strip()) for d in out), "| authors", sorted({d["author"] for d in out}), "| pages", sorted({d["page"] for d in out}))
