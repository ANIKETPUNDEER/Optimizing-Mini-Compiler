from .cfg import build


def defs(code):
    return {
        i: x.a
        for i, x in enumerate(code)
        if x.op
        in ("copy", "neg", "+", "-", "*", "/", "%", "==", "!=", "<", "<=", ">", ">=")
    }


def reaching(code):
    bs = build(code)
    ds = defs(code)
    names = set(ds.values())
    pseudo = {n: -(k + 1) for k, n in enumerate(sorted(names))}
    gen = []
    kill = []
    for b in bs:
        here = [i for i in range(b.start, b.end + 1) if i in ds]
        last = {ds[i]: i for i in here}
        g = set(last.values())
        k = {i for i, n in ds.items() if n in last and i not in g}
        gen.append(g)
        kill.append(k)
    ins = [set(pseudo.values()) for _ in bs]
    outs = [g | set(pseudo.values()) for g in gen]
    changed = True
    while changed:
        changed = False
        for i, b in enumerate(bs):
            inn = (
                set().union(*(outs[p] for p in b.pred))
                if b.pred
                else set(pseudo.values())
            )
            out = gen[i] | (inn - kill[i])
            if inn != ins[i] or out != outs[i]:
                ins[i] = inn
                outs[i] = out
                changed = True
    return {
        "blocks": bs,
        "gen": gen,
        "kill": kill,
        "in": ins,
        "out": outs,
        "defs": ds,
        "pseudo": pseudo,
    }


def assigned(x):
    return x.op in (
        "copy",
        "neg",
        "+",
        "-",
        "*",
        "/",
        "%",
        "==",
        "!=",
        "<",
        "<=",
        ">",
        ">=",
    )


def used(x):
    if x.op in ("copy", "neg"):
        return {x.b} if isinstance(x.b, str) else set()
    if x.op in ("+", "-", "*", "/", "%", "==", "!=", "<", "<=", ">", ">="):
        return {v for v in (x.b, x.c) if isinstance(v, str)}
    if x.op in ("print", "cjump"):
        return {x.a} if isinstance(x.a, str) else set()
    return set()


def liveness(code):
    bs = build(code)
    uses = []
    defs = []
    for b in bs:
        u = set()
        d = set()
        for x in code[b.start : b.end + 1]:
            u |= used(x) - d
            if assigned(x):
                d.add(x.a)
        uses.append(u)
        defs.append(d)
    ins = [set() for _ in bs]
    outs = [set() for _ in bs]
    changed = True
    while changed:
        changed = False
        for i in range(len(bs) - 1, -1, -1):
            out = set().union(*(ins[s] for s in bs[i].succ)) if bs[i].succ else set()
            inn = uses[i] | (out - defs[i])
            if inn != ins[i] or out != outs[i]:
                ins[i] = inn
                outs[i] = out
                changed = True
    return {"blocks": bs, "use": uses, "def": defs, "in": ins, "out": outs}


def variables(code):
    return {
        v
        for x in code
        for v in (x.a, x.b, x.c)
        if isinstance(v, str) and not v.startswith("L")
    }


def reaching_points(code):
    bs = build(code)
    ds = defs(code)
    names = variables(code)
    pseudo = {n: -(i + 1) for i, n in enumerate(sorted(names))}
    all_defs = {n: {i for i, v in ds.items() if v == n} | {pseudo[n]} for n in names}
    gen = []
    kill = []
    for b in bs:
        last = {}
        for i in range(b.start, b.end + 1):
            if i in ds:
                last[ds[i]] = i
        gen.append(set(last.values()))
        kill.append(
            set().union(*(all_defs[n] - {i} for n, i in last.items()))
            if last
            else set()
        )
    ins = [set(pseudo.values()) for _ in bs]
    outs = [set() for _ in bs]
    changed = True
    while changed:
        changed = False
        for i, b in enumerate(bs):
            inn = (
                set().union(*(outs[p] for p in b.pred))
                if b.pred
                else set(pseudo.values())
            )
            out = gen[i] | (inn - kill[i])
            if inn != ins[i] or out != outs[i]:
                ins[i] = inn
                outs[i] = out
                changed = True
    points = {}
    for n, b in enumerate(bs):
        state = set(ins[n])
        for i in range(b.start, b.end + 1):
            points[i] = set(state)
            if i in ds:
                state = (state - all_defs[ds[i]]) | {i}
    return points, ds, pseudo


def available_copies(code):
    bs = build(code)

    def meet(values):
        if not values:
            return {}
        out = dict(values[0])
        for value in values[1:]:
            out = {k: v for k, v in out.items() if value.get(k) == v}
        return out

    def step(state, x):
        state = {k: v for k, v in state.items() if k != x.a and v != x.a}
        if x.op == "copy" and isinstance(x.b, str):
            state[x.a] = state.get(x.b, x.b)
        return state

    ins = [{} for _ in bs]
    outs = [{} for _ in bs]
    changed = True
    while changed:
        changed = False
        for i, b in enumerate(bs):
            inn = meet([outs[p] for p in b.pred])
            state = dict(inn)
            for x in code[b.start : b.end + 1]:
                if assigned(x):
                    state = step(state, x)
            if inn != ins[i] or state != outs[i]:
                ins[i] = inn
                outs[i] = state
                changed = True
    points = {}
    for n, b in enumerate(bs):
        state = dict(ins[n])
        for i in range(b.start, b.end + 1):
            points[i] = dict(state)
            if assigned(code[i]):
                state = step(state, code[i])
    return points
