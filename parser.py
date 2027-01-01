"""
Recursive-descent parser for the token format produced by scanner.py.
"""

import ast


class ParserError(Exception):
    pass


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0

    def current(self):
        if self.position >= len(self.tokens):
            return ("$", "EOF")
        return self.tokens[self.position]

    def value(self):
        return self.current()[0]

    def kind(self):
        return self.current()[1]

    def is_name(self):
        return self.kind() in ("L_identifier", "C_identifier")

    def is_number(self):
        return self.kind() == "Constant"

    def advance(self):
        token = self.current()
        if token[1] != "EOF":
            self.position += 1
        return token

    def error(self, expected):
        value, kind = self.current()
        raise ParserError(
            f"Syntax error near token {self.position + 1}: "
            f"expected {expected}, found {value!r} ({kind})"
        )

    def match_value(self, expected):
        if self.value() == expected:
            self.advance()
            return True
        return False

    def expect_value(self, expected):
        if not self.match_value(expected):
            self.error(repr(expected))

    def expect_name(self):
        if self.is_name():
            return self.advance()
        self.error("identifier")

    def expect_number(self):
        if self.is_number():
            return self.advance()
        self.error("number")

    # S -> program N . V K begin I end .
    def parse(self):
        self.expect_value("program")
        self.expect_name()
        self.expect_value(".")
        self.parse_V()
        self.parse_K()
        self.expect_value("begin")
        self.parse_I()
        self.expect_value("end")
        self.expect_value(".")
        if self.kind() != "EOF":
            self.error("end of file")
        return True

    # V -> variable M ; | epsilon
    def parse_V(self):
        if self.match_value("variable"):
            self.parse_M()
            self.expect_value(";")

    # M -> N Y M'
    # M' -> , M | epsilon
    def parse_M(self):
        self.expect_name()
        self.parse_Y()
        while self.match_value(","):
            self.parse_M()

    # Y -> integer | real | boolean | char
    def parse_Y(self):
        if self.value() in ("integer", "real", "boolean", "char"):
            self.advance()
        else:
            self.error("integer, real, boolean, or char")

    # K -> constant Q ; | epsilon
    def parse_K(self):
        if self.match_value("constant"):
            self.parse_Q()
            self.expect_value(";")

    # Q -> N = F Q'
    # Q' -> , Q | epsilon
    def parse_Q(self):
        self.expect_name()
        self.expect_value("=")
        self.parse_F()
        while self.match_value(","):
            self.parse_Q()

    # F -> T G | string literal
    # Current scanner supports numeric constants and decimal fractions.
    # String literals are not supported by the supplied scanner implementation.
    def parse_F(self):
        self.expect_number()
        if self.match_value("."):
            self.expect_number()

    # I -> N = Z ; I | for N = T , T do I ; I | epsilon
    def parse_I(self):
        if self.is_name():
            self.advance()
            self.expect_value("=")
            self.parse_Z()
            self.expect_value(";")
            self.parse_I()
        elif self.match_value("for"):
            self.expect_name()
            self.expect_value("=")
            self.expect_number()
            self.expect_value(",")
            self.expect_number()
            self.expect_value("do")
            self.parse_I()
            self.expect_value(";")
            self.parse_I()
        # epsilon is valid only when lookahead is in FOLLOW(I) = {';', 'end'}.
        elif self.value() in (";", "end"):
            return
        else:
            self.error("identifier, 'for', ';', or 'end'")

    # Z -> P Z'
    # Z' -> or P Z' | and P Z' | epsilon
    def parse_Z(self):
        self.parse_P()
        while self.value() in ("or", "and"):
            self.advance()
            self.parse_P()

    # P -> not P | E R
    # R -> O E | epsilon
    def parse_P(self):
        if self.match_value("not"):
            self.parse_P()
            return

        self.parse_E()
        if self.value() in (">", "<", "="):
            self.advance()
            self.parse_E()

    # E -> U E'
    # E' -> (+ | - | * | /) U E' | epsilon
    def parse_E(self):
        self.parse_U()
        while self.value() in ("+", "-", "*", "/"):
            self.advance()
            self.parse_U()

    # U -> ( Z ) | N | F
    def parse_U(self):
        if self.match_value("("):
            self.parse_Z()
            self.expect_value(")")
        elif self.is_name():
            self.advance()
        elif self.is_number():
            self.parse_F()
        else:
            self.error("identifier, number, or '('")


def read_tokens(token_file):
    tokens = []
    with open(token_file, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                item = ast.literal_eval(line)
            except (ValueError, SyntaxError) as exc:
                raise ParserError(
                    f"Invalid token format in {token_file}, line {line_number}: {line}"
                ) from exc

            if (
                not isinstance(item, list)
                or len(item) != 2
                or not all(isinstance(part, str) for part in item)
            ):
                raise ParserError(
                    f"Invalid token entry in {token_file}, line {line_number}: {item!r}"
                )
            tokens.append((item[0], item[1]))
    return tokens


def parse_token_file(token_file):
    tokens = read_tokens(token_file)
    parser = Parser(tokens)
    parser.parse()
    return True
