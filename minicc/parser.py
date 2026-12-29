from .lexer import lex
from .ast_nodes import *


class Parser:
    def __init__(self, source):
        self.tokens = lex(source)
        self.i = 0

    def cur(self):
        return self.tokens[self.i]

    def take(self, text=None, kind=None):
        t = self.cur()
        if (text is not None and t.text != text) or (
            kind is not None and t.kind != kind
        ):
            raise SyntaxError(f"line {t.line}, column {t.col}: expected {text or kind}")
        self.i += 1
        return t

    def parse(self):
        body = []
        while self.cur().kind != "EOF":
            body.append(self.stmt())
        return Program(body)

    def block(self):
        self.take("{")
        x = []
        while self.cur().text != "}":
            x.append(self.stmt())
        self.take("}")
        return x

    def stmt(self):
        t = self.cur()
        if t.kind == "ID":
            name = self.take(kind="ID").text
            self.take("=")
            e = self.expr()
            self.take(";")
            return Assign(name, e)
        if t.kind == "PRINT":
            self.take()
            self.take("(")
            e = self.expr()
            self.take(")")
            self.take(";")
            return Print(e)
        if t.kind == "IF":
            self.take()
            self.take("(")
            c = self.expr()
            self.take(")")
            yes = self.block()
            no = []
            if self.cur().kind == "ELSE":
                self.take()
                no = self.block()
            return If(c, yes, no)
        if t.kind == "WHILE":
            self.take()
            self.take("(")
            c = self.expr()
            self.take(")")
            return While(c, self.block())
        raise SyntaxError(f"line {t.line}, column {t.col}: expected statement")

    def expr(self):
        return self.compare()

    def compare(self):
        x = self.add()
        while self.cur().text in ("==", "!=", "<", "<=", ">", ">="):
            x = Bin(self.take().text, x, self.add())
        return x

    def add(self):
        x = self.mul()
        while self.cur().text in ("+", "-"):
            x = Bin(self.take().text, x, self.mul())
        return x

    def mul(self):
        x = self.unary()
        while self.cur().text in ("*", "/", "%"):
            x = Bin(self.take().text, x, self.unary())
        return x

    def unary(self):
        if self.cur().text == "-":
            self.take()
            return Unary("-", self.unary())
        if self.cur().text == "(":
            self.take()
            x = self.expr()
            self.take(")")
            return x
        if self.cur().kind == "INT":
            return Num(int(self.take().text))
        if self.cur().kind == "ID":
            return Var(self.take().text)
        t = self.cur()
        raise SyntaxError(f"line {t.line}, column {t.col}: expected expression")


def parse(source):
    return Parser(source).parse()
