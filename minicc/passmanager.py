from .passes import constfold, constprop, copyprop, dce, algebraic, cse

PASSES = {
    "constfold": constfold,
    "constprop": constprop,
    "copyprop": copyprop,
    "dce": dce,
    "algebraic": algebraic,
    "cse": cse,
}


def run(code, names, fixpoint=False):
    log = []
    while True:
        any_change = False
        for name in names:
            code, changed = PASSES[name].run(code)
            log.append((name, changed))
            any_change |= changed
        if not fixpoint or not any_change:
            return code, log
