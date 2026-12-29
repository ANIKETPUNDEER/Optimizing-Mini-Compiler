from .ast_nodes import *
from .tac import Instr


class Gen:
    def __init__(self):
        self.code = []
        self.n = 0
        self.l = 0

    def tmp(self):
        self.n += 1
        return f"t{self.n}"

    def label(self):
        self.l += 1
        return f"L{self.l}"

    def emit(self, *x):
        self.code.append(Instr(*x))

    def expr(self, x):
        if isinstance(x, Num):
            return x.value
        if isinstance(x, Var):
            return x.name
        if isinstance(x, Unary):
            v = self.expr(x.expr)
            t = self.tmp()
            self.emit("neg", t, v)
            return t
        a = self.expr(x.left)
        b = self.expr(x.right)
        t = self.tmp()
        self.emit(x.op, t, a, b)
        return t

    def stmt(self, s):
        if isinstance(s, Assign):
            self.emit("copy", s.name, self.expr(s.expr))
        elif isinstance(s, Print):
            self.emit("print", self.expr(s.expr))
        elif isinstance(s, If):
            yes = self.label()
            end = self.label()
            no = self.label() if s.no else end
            self.emit("cjump", self.expr(s.cond), yes, no)
            self.emit("label", yes)
            for x in s.yes:
                self.stmt(x)
            self.emit("jump", end)
            if s.no:
                self.emit("label", no)
                for x in s.no:
                    self.stmt(x)
            self.emit("label", end)
        elif isinstance(s, While):
            top = self.label()
            yes = self.label()
            end = self.label()
            self.emit("label", top)
            self.emit("cjump", self.expr(s.cond), yes, end)
            self.emit("label", yes)
            for x in s.body:
                self.stmt(x)
            self.emit("jump", top)
            self.emit("label", end)


def generate(tree):
    g = Gen()
    for s in tree.body:
        g.stmt(s)
    g.emit("halt")
    return g.code
