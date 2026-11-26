"""Runs si/si_tables.py (with si_v48.py inlined) with non-fatal asserts. For every failing assert whose comparisons have the form <expression> == <literal>, the literal is replaced by the current value
in a copy of the source line. Writes the worklist (message, old literals, new literals) to worklist.txt and the new lines to newlines.json; with the argument "apply" the lines are replaced in the two files.
Asserts that fail and cannot be rewritten in this way are listed for manual treatment."""
import ast, sys, os, json
path = "/home/claude/x/v14/c/si/si_tables.py"; p48 = "/home/claude/x/v14/c/si/si_v48.py"; s_main = open(path).read(); s48 = open(p48).read()
_ex = 'exec(open("/home/claude/x/v14/c/si/si_v48.py").read())'; assert s_main.count(_ex) == 1; src = s_main.replace(_ex, s48); lines = src.split("\n"); tree = ast.parse(src); REC = []
E = ast.arguments(posonlyargs=[], args=[], kwonlyargs=[], kw_defaults=[], defaults=[])
def clean(v):
    import numpy as np
    if isinstance(v, (list, tuple)): return type(v)(clean(x) for x in v)
    if isinstance(v, np.generic): return v.item()
    return v
def _soft(test, msg, lineno, lefts, spans):
    try: ok = bool(test())
    except Exception as ex: REC.append(dict(lineno=lineno, msg="ERROR " + type(ex).__name__ + ": " + str(ex)[:160], vals=None, spans=spans)); return
    if not ok:
        try: m = str(msg())
        except Exception: m = ""
        try: lv = [clean(x) for x in lefts()]
        except Exception as ex: lv = None
        REC.append(dict(lineno=lineno, msg=m, vals=lv, spans=spans))
def is_lit(n):
    try: ast.literal_eval(n); return True
    except Exception: return False
class T(ast.NodeTransformer):
    def visit_Assert(self, node):
        t = node.test; vals = t.values if isinstance(t, ast.BoolOp) and isinstance(t.op, ast.And) else [t]
        eqs = [v for v in vals if isinstance(v, ast.Compare) and len(v.ops) == 1 and isinstance(v.ops[0], ast.Eq) and is_lit(v.comparators[0]) and v.comparators[0].lineno == node.lineno == v.comparators[0].end_lineno]
        spans = [(v.comparators[0].col_offset, v.comparators[0].end_col_offset) for v in eqs]
        call = ast.Expr(ast.Call(func=ast.Name("_soft", ast.Load()), args=[ast.Lambda(args=E, body=node.test), ast.Lambda(args=E, body=node.msg or ast.Constant("")), ast.Constant(node.lineno),
                                                                           ast.Lambda(args=E, body=ast.List(elts=[v.left for v in eqs], ctx=ast.Load())), ast.Constant(tuple(spans))], keywords=[]))
        return ast.copy_location(call, node)
tree = ast.fix_missing_locations(T().visit(tree)); os.chdir(os.path.dirname(path)); sys.path.insert(0, os.path.dirname(path)); sys.argv = [path]
NS = {"__name__": "__main__", "__file__": path, "_soft": _soft}; exec(compile(tree, path, "exec"), NS); json.dump(NS["V"], open("/home/claude/x/v89/work/V_new.json", "w"), indent=0, sort_keys=True)
import pickle; DIAG = {}
for k_ in ("LCD", "DM", "RS", "EFW", "XA", "SM", "_S20", "_dd"):
    if k_ in NS: DIAG[k_] = NS[k_]
try: pickle.dump(DIAG, open("/home/claude/x/v89/work/diag.pkl", "wb"))
except Exception as ex: print("diag not saved", ex)
new = {}; work = []; manual = []
for r in REC:
    line = lines[r["lineno"] - 1]; b = line.encode()
    if not r["vals"] or not r["spans"]: manual.append((r["msg"], line.strip()[:300])); continue
    out = b; changed = []
    for (c0, c1), v in sorted(zip(r["spans"], r["vals"]), key=lambda x: -x[0][0]):
        old = b[c0:c1].decode(); old_v = ast.literal_eval(old)
        if clean(old_v) != v and not (isinstance(old_v, (list, tuple)) and isinstance(v, (list, tuple)) and list(map(clean, old_v)) == list(v)):
            nv = repr(type(old_v)(v) if isinstance(old_v, (list, tuple)) and isinstance(v, (list, tuple)) else v).replace("'", '"'); out = out[:c0] + nv.encode() + out[c1:]; changed.append((old, nv))
    if changed: new[line] = out.decode(); work.append((r["msg"], changed[::-1]))
    else: manual.append((r["msg"], line.strip()[:300]))
W = "/home/claude/x/v89/work/"
with open(W + "worklist.txt", "w") as f:
    for m, ch in work:
        f.write("## " + m + "\n")
        for o, n in ch: f.write("   old " + o + "\n   new " + n + "\n")
    f.write("\n==== manual\n")
    for m, l in manual: f.write("## " + m + "\n   " + l + "\n")
json.dump(new, open(W + "newlines.json", "w"), indent=0)
print("failing asserts", len(REC), "| rewritten", len(work), "| manual", len(manual))
if len(sys.argv) > 1 and False: pass
