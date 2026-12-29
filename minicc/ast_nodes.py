from dataclasses import dataclass


@dataclass
class Num:
    value: int


@dataclass
class Var:
    name: str


@dataclass
class Unary:
    op: str
    expr: object


@dataclass
class Bin:
    op: str
    left: object
    right: object


@dataclass
class Assign:
    name: str
    expr: object


@dataclass
class Print:
    expr: object


@dataclass
class If:
    cond: object
    yes: list
    no: list


@dataclass
class While:
    cond: object
    body: list


@dataclass
class Program:
    body: list


def dump(node, depth=0):
    pad = "  " * depth
    if isinstance(node, list):
        return "\n".join(dump(x, depth) for x in node)
    if isinstance(node, (Num, Var)):
        return f"{pad}{type(node).__name__}({node.value if isinstance(node, Num) else node.name})"
    if isinstance(node, Program):
        return pad + "Program\n" + dump(node.body, depth + 1)
    if isinstance(node, Assign):
        return pad + f"Assign({node.name})\n" + dump(node.expr, depth + 1)
    if isinstance(node, (Unary, Bin)):
        return (
            pad
            + f"{type(node).__name__}({node.op})\n"
            + dump(node.expr if isinstance(node, Unary) else node.left, depth + 1)
            + ("" if isinstance(node, Unary) else "\n" + dump(node.right, depth + 1))
        )
    if isinstance(node, Print):
        return pad + "Print\n" + dump(node.expr, depth + 1)
    if isinstance(node, If):
        return (
            pad
            + "If\n"
            + dump(node.cond, depth + 1)
            + "\n"
            + dump(node.yes, depth + 1)
            + (("\n" + pad + "Else\n" + dump(node.no, depth + 1)) if node.no else "")
        )
    if isinstance(node, While):
        return (
            pad
            + "While\n"
            + dump(node.cond, depth + 1)
            + "\n"
            + dump(node.body, depth + 1)
        )
