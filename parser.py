import re

class ParserError(Exception):
    pass

KEYWORDS = {
    "program", "variable", "constant",
    "begin", "end", "integer", "real",
    "boolean", "char", "for", "do",
    "and", "or", "not"
}

def tokenize(source):

    tokens = []

    pattern = re.compile(
        r"""
        (?P<SPACE>\s+)
        |(?P<STRING>'[^'\n]*'|"[^"\n]*"|‘[^’\n]*’|“[^”\n]*”)
        |(?P<NUMBER>\d+(?:\.\d+)?)
        |(?P<IDENTIFIER>[A-Za-z_][A-Za-z0-9_]*)
        |(?P<OPERATOR>:=|>=|<=|<>|[+\-*/<>=])
        |(?P<SYMBOL>[.,;()])
        """,
        re.VERBOSE
    )

    position = 0
    line_number = 1

    while position < len(source):

        match = pattern.match(source, position)

        if not match:

            column = position - source.rfind("\n", 0, position)

            raise ParserError(
                f"Unknown character {source[position]!r} "
                f"at line {line_number}, column {column}"
            )

        token_type = match.lastgroup
        value = match.group()
        token_line = line_number

        line_number += value.count("\n")
        position = match.end()

        if token_type == "SPACE":
            continue

        if token_type == "STRING":
            tokens.append((value, "String", token_line))

        elif token_type == "NUMBER":

            if "." in value:
                integer_part, decimal_part = value.split(".")

                tokens.append(
                    (integer_part, "Constant", token_line)
                )

                tokens.append(
                    (".", "special character", token_line)
                )

                tokens.append(
                    (decimal_part, "Constant", token_line)
                )

            else:
                tokens.append(
                    (value, "Constant", token_line)
                )

        elif token_type == "IDENTIFIER":

            if value.lower() in KEYWORDS:
                tokens.append(
                    (value.lower(), "keyword", token_line)
                )

            elif value[0].isupper():
                tokens.append(
                    (value, "C_identifier", token_line)
                )

            else:
                tokens.append(
                    (value, "L_identifier", token_line)
                )

        elif token_type in ("OPERATOR", "SYMBOL"):

            tokens.append(
                (value, "special character", token_line)
            )

    return tokens

class Parser:

    def __init__(self, tokens):

        self.tokens = tokens
        self.position = 0
        self.rules = []

    def record(self, rule):

        self.rules.append(rule)

    def current(self):

        if self.position >= len(self.tokens):

            last_line = self.tokens[-1][2] if self.tokens else 1

            return ("$", "EOF", last_line)

        return self.tokens[self.position]

    def value(self):

        return self.current()[0]

    def kind(self):

        return self.current()[1]

    def is_name(self):

        return self.kind() in (
            "L_identifier",
            "C_identifier"
        )

    def is_number(self):

        return self.kind() == "Constant"

    def advance(self):

        token = self.current()

        if token[1] != "EOF":
            self.position += 1

        return token

    def error(self, expected):

        value, kind, line_number = self.current()

        raise ParserError(
            f"Syntax error at line {line_number}: "
            f"expected {expected}, "
            f"found {value!r} ({kind})"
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

        self.record("S -> program N . V K begin I end .")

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

        if self.value() == "variable":

            self.record("V -> variable M ;")

            self.advance()
            self.parse_M()
            self.expect_value(";")

        else:

            self.record("V -> epsilon")
    # M -> N Y M'
    # M' -> , M | epsilon

    def parse_M(self):

        self.record("M -> N Y M'")

        self.expect_name()
        self.parse_Y()

        if self.value() == ",":

            self.record("M' -> , M")

            self.advance()
            self.parse_M()

        else:

            self.record("M' -> epsilon")

    # Y -> integer | real | boolean | char

    def parse_Y(self):

        if self.value() in (
            "integer", "real", "boolean", "char"
        ):

            self.record("Y -> " + self.value())
            self.advance()

        else:

            self.error(
                "integer, real, boolean, or char"
            )
    # K -> constant Q ; | epsilon

    def parse_K(self):

        if self.value() == "constant":

            self.record("K -> constant Q ;")

            self.advance()
            self.parse_Q()
            self.expect_value(";")

        else:

            self.record("K -> epsilon")

    # Q -> N = F Q'
    # Q' -> , Q | epsilon

    def parse_Q(self):

        self.record("Q -> N = F Q'")

        self.expect_name()
        self.expect_value("=")
        self.parse_F()

        if self.value() == ",":

            self.record("Q' -> , Q")

            self.advance()
            self.parse_Q()

        else:

            self.record("Q' -> epsilon")

    # F -> T G | string
    # G -> . T | epsilon

    def parse_F(self):

        if self.kind() == "String":

            self.record("F -> string")
            self.advance()
            return

        self.record("F -> T G")

        self.expect_number()

        if self.match_value("."):

            self.record("G -> . T")
            self.expect_number()

        else:

            self.record("G -> epsilon")

    # I -> N = Z ; I
    #    | for N = T , T do I ; I
    #    | epsilon

    def parse_I(self):

        if self.is_name():

            self.record("I -> N = Z ; I")

            self.advance()
            self.expect_value("=")

            self.parse_Z()
            self.expect_value(";")

            self.parse_I()

        elif self.value() == "for":

            self.record("I -> for N = T , T do I ; I")

            self.advance()
            self.expect_name()
            self.expect_value("=")

            self.expect_number()
            self.expect_value(",")

            self.expect_number()
            self.expect_value("do")

            self.parse_I()
            self.expect_value(";")

            self.parse_I()

        elif self.value() in (";", "end"):

            self.record("I -> epsilon")

        else:

            self.error(
                "identifier, 'for', ';', or 'end'"
            )

    # Z -> P Z'
    # Z' -> or P Z' | and P Z' | epsilon

    def parse_Z(self):

        self.record("Z -> P Z'")

        self.parse_P()

        while self.value() in ("or", "and"):

            operator = self.value()

            self.record(
                "Z' -> " + operator + " P Z'"
            )

            self.advance()
            self.parse_P()

        self.record("Z' -> epsilon")

    # P -> not P | E R
    # R -> O E | epsilon

    def parse_P(self):

        if self.match_value("not"):

            self.record("P -> not P")
            self.parse_P()

        else:

            self.record("P -> E R")

            self.parse_E()

            if self.value() in (">", "<", "="):

                self.record("R -> O E")
                self.record("O -> " + self.value())

                self.advance()
                self.parse_E()

            else:

                self.record("R -> epsilon")

    # E -> U E'
    # E' -> + U E' | - U E'
    #     | * U E' | / U E' | epsilon

    def parse_E(self):

        self.record("E -> U E'")

        self.parse_U()

        while self.value() in ("+", "-", "*", "/"):

            operator = self.value()

            self.record(
                "E' -> " + operator + " U E'"
            )

            self.advance()
            self.parse_U()

        self.record("E' -> epsilon")

    # U -> ( Z ) | N | F

    def parse_U(self):

        if self.match_value("("):

            self.record("U -> (Z)")

            self.parse_Z()
            self.expect_value(")")

        elif self.is_name():

            self.record("U -> N")
            self.advance()

        elif self.is_number() or self.kind() == "String":

            self.record("U -> F")
            self.parse_F()

        else:

            self.error(
                "identifier, number, string, or '('"
            )

def parse_source_file(source_file, rules_file):
    parser = None
    try:

        with open(source_file, "r", encoding="utf-8") as file:
            source = file.read()

        tokens = tokenize(source)

        parser = Parser(tokens)
        parser.parse()

        with open(rules_file, "w", encoding="utf-8") as file:

            file.write("PARSER RULES USED:\n\n")

            for rule in parser.rules:
                file.write(rule + "\n")

            file.write(
                "\nProgram accepted: no syntax errors.\n"
            )

        return True

    except (ParserError, OSError) as exc:

        with open(rules_file, "w", encoding="utf-8") as file:

            file.write(
                "PARSER RULES USED BEFORE THE ERROR:\n\n"
            )

            if parser is not None:

                for rule in parser.rules:
                    file.write(rule + "\n")

            file.write("\n" + str(exc) + "\n")

        raise

