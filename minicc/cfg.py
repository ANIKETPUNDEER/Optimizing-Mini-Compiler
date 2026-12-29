from dataclasses import dataclass


@dataclass
class Block:
    start: int
    end: int
    succ: list
    pred: list


def build(code):
    leaders = {0}
    labels = {x.a: i for i, x in enumerate(code) if x.op == "label"}
    for i, x in enumerate(code):
        if x.op == "label":
            leaders.add(i)
        if x.op in ("jump", "cjump"):
            leaders.add(labels[x.a if x.op == "jump" else x.b])
            if x.op == "cjump":
                leaders.add(labels[x.c])
            if i + 1 < len(code):
                leaders.add(i + 1)
    starts = sorted(leaders)
    blocks = [
        Block(s, (starts[n + 1] - 1 if n + 1 < len(starts) else len(code) - 1), [], [])
        for n, s in enumerate(starts)
    ]
    by = {b.start: i for i, b in enumerate(blocks)}
    for n, b in enumerate(blocks):
        x = code[b.end]
        targets = []
        if x.op == "jump":
            targets = [labels[x.a]]
        elif x.op == "cjump":
            targets = [labels[x.b], labels[x.c]]
        elif x.op != "halt" and n + 1 < len(blocks):
            targets = [blocks[n + 1].start]
        b.succ = [by[t] for t in targets]
        for q in b.succ:
            blocks[q].pred.append(n)
    return blocks


def dump(code, blocks=None):
    blocks = blocks or build(code)
    rows = []
    for i, b in enumerate(blocks):
        rows.append(
            f"B{i} [{b.start}-{b.end}] succ={b.succ} pred={b.pred}\n"
            + "\n".join(f"  {j}: {code[j]}" for j in range(b.start, b.end + 1))
        )
    return "\n".join(rows)


def dot(code):
    bs = build(code)
    return (
        "digraph cfg {\n"
        + "".join(
            f'B{i} [label="B{i}\\n{b.start}-{b.end}"];\n' for i, b in enumerate(bs)
        )
        + "".join(f"B{i} -> B{j};\n" for i, b in enumerate(bs) for j in b.succ)
        + "}\n"
    )
