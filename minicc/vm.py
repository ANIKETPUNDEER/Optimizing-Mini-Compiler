def trunc(a, b):
    return abs(a) // abs(b) * (1 if a * b >= 0 else -1)


def calc(op, a, b=None):
    if op == "neg":
        return -a
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if op == "/":
        return trunc(a, b)
    if op == "%":
        return a - trunc(a, b) * b
    return int(
        {
            "==": a == b,
            "!=": a != b,
            "<": a < b,
            "<=": a <= b,
            ">": a > b,
            ">=": a >= b,
        }[op]
    )


def run(code, step_limit=1000000):
    labels = {x.a: i for i, x in enumerate(code) if x.op == "label"}
    env = {}
    out = []
    pc = 0
    steps = 0

    def val(x):
        return env.get(x, 0) if isinstance(x, str) else x

    while pc < len(code):
        if steps >= step_limit:
            raise RuntimeError("step limit exceeded")
        x = code[pc]
        steps += 1
        if x.op == "halt":
            break
        if x.op == "copy":
            env[x.a] = val(x.b)
        elif x.op == "neg":
            env[x.a] = calc("neg", val(x.b))
        elif x.op in ("+", "-", "*", "/", "%", "==", "!=", "<", "<=", ">", ">="):
            a, b = val(x.b), val(x.c)
            if x.op in ("/", "%") and b == 0:
                raise RuntimeError("division by zero")
            env[x.a] = calc(x.op, a, b)
        elif x.op == "print":
            out.append(val(x.a))
        elif x.op == "jump":
            pc = labels[x.a]
            continue
        elif x.op == "cjump":
            pc = labels[x.b if val(x.a) else x.c]
            continue
        pc += 1
    return out, steps


def equivalent(a, b):
    try:
        return run(a)[0] == run(b)[0]
    except RuntimeError:
        return False
