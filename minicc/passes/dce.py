from ..analysis import liveness, assigned, used


def run(code):
    data = liveness(code)
    remove = set()
    for n, b in enumerate(data["blocks"]):
        live = set(data["out"][n])
        for i in range(b.end, b.start - 1, -1):
            x = code[i]
            safe = x.op not in ("/", "%")
            if assigned(x) and safe and x.a not in live:
                remove.add(i)
            else:
                if assigned(x):
                    live.discard(x.a)
                live |= used(x)
    return [x for i, x in enumerate(code) if i not in remove], bool(remove)
