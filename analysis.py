import csv
import math
from collections import defaultdict
from pathlib import Path
from minicc.parser import parse
from minicc.codegen import generate
from minicc.passmanager import run
from minicc.vm import run as vmrun

ROOT = Path(__file__).parent
OUT = ROOT / "outputs"
PASSES = ("constfold", "constprop", "copyprop", "algebraic", "cse", "dce")


def geo(values):
    return math.prod(values) ** (1 / len(values))


def write(name, rows):
    with (OUT / name).open("w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)


def table(rows):
    return "\n".join("| " + " | ".join(map(str, row)) + " |" for row in rows)


def main():
    with (OUT / "results.csv").open(newline="") as f:
        data = list(csv.DictReader(f))
    by = defaultdict(list)
    for row in data:
        by[row["benchmark"]].append(row)
    index = {name: {row["sequence"]: row for row in rows} for name, rows in by.items()}
    fixpoint = {}
    human = "+".join(PASSES)
    for file in sorted((ROOT / "minicc/benchmarks").glob("*.src")):
        base = generate(parse(file.read_text()))
        code, _ = run(base, list(PASSES), True)
        fixpoint[file.stem] = (len(code), vmrun(code)[1])
    summary = [
        [
            "benchmark",
            "base_static",
            "base_dynamic",
            "best_static",
            "worst_static",
            "best_dynamic",
            "worst_dynamic",
            "distinct_outcomes",
            "best_count",
            "best_percent",
            "shortest_best",
            "fixpoint_static",
            "fixpoint_dynamic",
        ]
    ]
    best = {}
    per_best = []
    for name, rows in sorted(by.items()):
        base = index[name]["none"]
        work = [r for r in rows if r["sequence"] != "none"]
        sd = [int(r["static"]) for r in work]
        dy = [int(r["dynamic"]) for r in work]
        low = min(dy)
        winners = [r for r in work if int(r["dynamic"]) == low]
        short = min(winners, key=lambda r: (r["sequence"].count("+"), r["sequence"]))
        best[name] = short["sequence"]
        per_best.append(low / int(base["dynamic"]))
        label = "none needed" if low == int(base["dynamic"]) else short["sequence"]
        summary.append(
            [
                name,
                base["static"],
                base["dynamic"],
                min(sd),
                max(sd),
                low,
                max(dy),
                len({(r["static"], r["dynamic"]) for r in work}),
                len(winners),
                f"{100*len(winners)/len(work):.3f}",
                label,
                *fixpoint[name],
            ]
        )
    write("benchmark_summary.csv", summary)
    sequences = sorted(set(r["sequence"] for r in data if r["sequence"] != "none"))
    fixed = []
    for seq in sequences:
        values = [
            int(index[name][seq]["dynamic"]) / int(index[name]["none"]["dynamic"])
            for name in by
        ]
        fixed.append([seq, f"{geo(values):.8f}"])
    fixed.sort(key=lambda r: float(r[1]))
    write("fixed_sequences.csv", [["sequence", "geomean_dynamic_ratio"]] + fixed)
    fixed_best = fixed[0][0]
    ratio = float(fixed[0][1])
    ties = [r for r in fixed if r[1] == fixed[0][1]]
    reached = [
        name
        for name in sorted(by)
        if int(index[name][fixed_best]["dynamic"])
        == min(int(r["dynamic"]) for r in by[name] if r["sequence"] != "none")
    ]
    misses = [name for name in sorted(by) if name not in reached]
    ordered = [
        [
            "first",
            "second",
            "benchmark",
            "first_static",
            "first_dynamic",
            "second_static",
            "second_dynamic",
        ]
    ]
    for a in PASSES:
        for b in PASSES:
            if a != b:
                for name in sorted(by):
                    one = index[name][a + "+" + b]
                    two = index[name][b + "+" + a]
                    if (one["static"], one["dynamic"]) != (
                        two["static"],
                        two["dynamic"],
                    ):
                        ordered.append(
                            [
                                a,
                                b,
                                name,
                                one["static"],
                                one["dynamic"],
                                two["static"],
                                two["dynamic"],
                            ]
                        )
    unordered = [
        [
            "first",
            "second",
            "benchmark",
            "first_static",
            "first_dynamic",
            "second_static",
            "second_dynamic",
        ]
    ]
    for i, a in enumerate(PASSES):
        for b in PASSES[i + 1 :]:
            for name in sorted(by):
                one = index[name][a + "+" + b + "+dce"]
                two = index[name][b + "+" + a + "+dce"]
                unordered.append(
                    [
                        a,
                        b,
                        name,
                        one["static"],
                        one["dynamic"],
                        two["static"],
                        two["dynamic"],
                    ]
                )
    write("pairwise.csv", ordered + [[]] + unordered)
    needed = [
        ["benchmark", "best_sequence", "removed_pass", "static_loss", "dynamic_loss"]
    ]
    for name in sorted(by):
        seq = best[name].split("+")
        for i, pass_name in enumerate(seq):
            shorter = "+".join(seq[:i] + seq[i + 1 :]) or "none"
            one = index[name][best[name]]
            two = index[name][shorter]
            needed.append(
                [
                    name,
                    best[name],
                    pass_name,
                    int(two["static"]) - int(one["static"]),
                    int(two["dynamic"]) - int(one["dynamic"]),
                ]
            )
    write("best_pass_losses.csv", needed)
    lines = [
        "# Optimization analysis",
        "",
        f"Benchmarks: {len(by)}. Sequence rows per benchmark: {len(next(iter(by.values())))-1}.",
        "",
        "## RQ1",
        "",
        table(summary),
        "",
        "## RQ2",
        "",
        f"Best fixed sequence: `{fixed_best}` with geometric-mean dynamic ratio {ratio:.8f}.",
        f"{len(ties)} sequences tie for the best geometric mean.",
        f"{len(reached)} of {len(by)} benchmarks reach per-program best with the single best fixed sequence.",
        f'Misses: {", ".join(misses) or "none"}.',
        f"Geometric mean of per-program best dynamic ratios: {geo(per_best):.8f}.",
        f'Fixpoint pipeline `{human}` has geometric-mean dynamic ratio {geo([fixpoint[name][1]/int(index[name]["none"]["dynamic"]) for name in by]):.8f}; it applies more than six pass runs.',
        "",
        table([["sequence", "geomean_dynamic_ratio"]] + fixed),
        "",
        "## RQ3",
        "",
        "Ordered pairs that differ:",
        "",
        table(ordered),
        "",
        "Unordered pairs with DCE after both orders:",
        "",
        table(unordered),
        "",
        "Best-sequence pass deletion losses:",
        "",
        table(needed),
    ]
    (OUT / "analysis.md").write_text("\n".join(lines) + "\n", newline="\n")


if __name__ == "__main__":
    main()
