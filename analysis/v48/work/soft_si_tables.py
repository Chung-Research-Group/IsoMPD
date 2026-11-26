"""Runs si/si_tables.py with every assert turned into a report line, so that all statements that no longer agree with the result tables are listed in one pass.
For asserts of the form A == B (also joined by 'and'), the current values of the left-hand sides are printed."""
import ast, sys, os
path = "/home/claude/x/v14/c/si/si_tables.py"; src = open(path).read(); _ex = 'exec(open("/home/claude/x/v14/c/si/si_v48.py").read())'; assert src.count(_ex) == 1; src = src.replace(_ex, open("/home/claude/x/v14/c/si/si_v48.py").read()); tree = ast.parse(src); FAILS = []
E = ast.arguments(posonlyargs=[], args=[], kwonlyargs=[], kw_defaults=[], defaults=[])
def _soft(test, msg, seg, lefts):
    try: ok = bool(test())
    except Exception as ex: ok = False; FAILS.append(("ERROR " + type(ex).__name__ + ": " + str(ex)[:200], seg, None)); return
    if not ok:
        try: m = msg()
        except Exception: m = ""
        try: lv = lefts()
        except Exception as ex: lv = "<%s>" % ex
        FAILS.append((str(m), seg, lv))
class T(ast.NodeTransformer):
    def visit_Assert(self, node):
        seg = ast.get_source_segment(src, node) or ""
        t = node.test; vals = t.values if isinstance(t, ast.BoolOp) and isinstance(t.op, ast.And) else [t]
        lefts = [v.left for v in vals if isinstance(v, ast.Compare) and len(v.ops) == 1 and isinstance(v.ops[0], ast.Eq)]
        call = ast.Expr(ast.Call(func=ast.Name("_soft", ast.Load()), args=[ast.Lambda(args=E, body=node.test), ast.Lambda(args=E, body=node.msg or ast.Constant("")), ast.Constant(seg[:400]), ast.Lambda(args=E, body=ast.List(elts=lefts, ctx=ast.Load()))], keywords=[]))
        return ast.copy_location(call, node)
tree = ast.fix_missing_locations(T().visit(tree)); os.chdir(os.path.dirname(path)); sys.path.insert(0, os.path.dirname(path)); sys.argv = [path]
exec(compile(tree, path, "exec"), {"__name__": "__main__", "__file__": path, "_soft": _soft})
print("\n================ statements that do not hold: %d" % len(FAILS))
for m, seg, lv in FAILS:
    print("\n--", m); print("   now:", lv); print("   src:", seg[:330])
