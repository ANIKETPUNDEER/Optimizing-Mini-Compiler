from ..tac import Instr
from ..analysis import reaching_points


def run(code):
    points, defs, pseudo = reaching_points(code)
    inverse = {d: n for n, d in pseudo.items()}
    out = []
    changed = False
    for i, x in enumerate(code):
        y = Instr(x.op, x.a, x.b, x.c)

        def use(v):
            if not isinstance(v, str):
                return v
            found = []
            for d in points[i]:
                if (
                    d >= 0
                    and defs.get(d) == v
                    and code[d].op == "copy"
                    and isinstance(code[d].b, int)
                ):
                    found.append(code[d].b)
                if d < 0 and inverse[d] == v:
                    found.append(0)
            related = [
                d
                for d in points[i]
                if (d >= 0 and defs.get(d) == v) or (d < 0 and inverse[d] == v)
            ]
            return (
                found[0]
                if found and len(found) == len(related) and len(set(found)) == 1
                else v
            )

        if x.op in ("copy", "neg", "print", "cjump"):
            y.b = use(x.b) if x.op in ("copy", "neg") else y.b
            y.a = use(x.a) if x.op in ("print", "cjump") else y.a
        elif x.op in ("+", "-", "*", "/", "%", "==", "!=", "<", "<=", ">", ">="):
            y.b = use(x.b)
            y.c = use(x.c)
        changed |= y != x
        out.append(y)
    return out, changed
