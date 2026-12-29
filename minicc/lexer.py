from dataclasses import dataclass


@dataclass
class Token:
    kind: str
    text: str
    line: int
    col: int


def lex(source):
    out = []
    i = 0
    line = 1
    col = 1
    while i < len(source):
        c = source[i]
        if c in " \t\r":
            i += 1
            col += 1
            continue
        if c == "\n":
            i += 1
            line += 1
            col = 1
            continue
        if source[i : i + 2] == "//":
            while i < len(source) and source[i] != "\n":
                i += 1
                col += 1
            continue
        start = col
        if c.isdigit():
            j = i
            while i < len(source) and source[i].isdigit():
                i += 1
                col += 1
            out.append(Token("INT", source[j:i], line, start))
            continue
        if c.isalpha() or c == "_":
            j = i
            while i < len(source) and (source[i].isalnum() or source[i] == "_"):
                i += 1
                col += 1
            text = source[j:i]
            out.append(
                Token(
                    text.upper() if text in ("if", "else", "while", "print") else "ID",
                    text,
                    line,
                    start,
                )
            )
            continue
        two = source[i : i + 2]
        if two in ("==", "!=", "<=", ">="):
            out.append(Token("OP", two, line, col))
            i += 2
            col += 2
            continue
        if c in "+-*/%<>=;(){}":
            out.append(Token("OP", c, line, col))
            i += 1
            col += 1
            continue
        raise SyntaxError(f"line {line}, column {col}: unexpected {c!r}")
    out.append(Token("EOF", "", line, col))
    return out


def dump(tokens):
    return "\n".join(f"{t.line}:{t.col} {t.kind} {t.text}" for t in tokens)
