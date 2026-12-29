from dataclasses import dataclass


@dataclass
class Instr:
    op: str
    a: object = None
    b: object = None
    c: object = None

    def __str__(self):
        if self.op == "label":
            return f"{self.a}:"
        if self.op == "jump":
            return f"goto {self.a}"
        if self.op == "cjump":
            return f"if {self.a} goto {self.b} else {self.c}"
        if self.op == "print":
            return f"print {self.a}"
        if self.op == "halt":
            return "halt"
        if self.op == "copy":
            return f"{self.a} = {self.b}"
        if self.op == "neg":
            return f"{self.a} = -{self.b}"
        return f"{self.a} = {self.b} {self.op} {self.c}"


def dump(code):
    return "\n".join(f"{i:03}: {x}" for i, x in enumerate(code))
