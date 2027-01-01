import re
class ParserError(Exception):
    pass
KEYWORDS = {"program", "variable", "integer", "real", "boolean",
             "char", "constant", "begin", "end", "for", "do", "or", "and", "not"}
def tokenize(source):
    tokens = []
    pattern = re.compile(r"""
    (?P<SPACE>\s+)|
    (?P<STRING>'[^'\n]*'|
    "[^"\n]*"|
    ‘[^’\n]*’|
    “[^”\n]*”)|
    (?P<NUMBER>\d+(?:\.\d+)?)|
    (?P<IDENTIFIER>[A-Za-z_][A-Za-z0-9_]*)|
    (?P<OPERATOR>:=|>=|<=|<>|[+\-*/<>=])|
    (?P<SYMBOL>[.,;()])""", re.VERBOSE)
    position = 0
    line_number = 1
    while position < len(source):
        match = pattern.match(source, position)
        if not match:
            column = position - source.rfind("\n", 0, position)
            raise ParserError(f"Unknown character {source[position]!r} at line {line_number}, column {column}")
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
                tokens.append((integer_part, "Constant", token_line))
                tokens.append((".", "special character", token_line))
                tokens.append((decimal_part, "Constant", token_line))
            else:
                tokens.append((value, "Constant", token_line))
        elif token_type == "IDENTIFIER":
            if value.lower() in KEYWORDS:
                tokens.append((value.lower(), "keyword", token_line))
            elif value[0].isupper():
                tokens.append((value, "C_identifier", token_line))
            else:
                tokens.append((value, "L_identifier", token_line))
        elif token_type in ("OPERATOR", "SYMBOL"):
            tokens.append((value, "special character", token_line))
    return tokens
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0
        self.rules = []
    def current(self):
        if self.position < len(self.tokens):
            return self.tokens[self.position]
        return None
    def value(self):
        token = self.current()
        return token[0] if token is not None else None
    def kind(self):
        token = self.current()
        return token[1] if token is not None else None
    def advance(self):
        if self.current() is not None:
            self.position += 1
    def record(self, rule):
        self.rules.append(rule)
    def error(self, message):
        token = self.current()
        line = token[2] if token is not None else (self.tokens[-1][2] if self.tokens else 1)
        found = repr(self.value()) if token is not None else "end of file"
        raise ParserError(f"Syntax error at line {line}: {message}. Found {found}")
    def is_number(self):
        return self.kind() == "Constant"
    def is_name(self):
        return self.kind() in ("L_identifier", "C_identifier")
    def match_value(self, expected):
        return self.value() == expected
    def expect_value(self, expected):
        if self.match_value(expected):
            self.advance()
        else:
            self.error(f"Expected {expected!r}")
    def expect_name(self):
        if self.is_name():
            self.advance()
        else:
            self.error("Expected an identifier")
    def expect_number(self):
        if self.is_number():
            self.advance()
        else:
            self.error("Expected a constant")
    def parse(self):
        self.parse_S()
        if self.current() is not None:
            self.error("Unexpected token after the end of the program")
        return self.rules
    # S -> program N . V K begin I end .
    def parse_S(self):
        self.record("S -> program N . V K begin I end .")
        self.expect_value("program")
        self.parse_N()
        self.expect_value(".")
        self.parse_V()
        self.parse_K()
        self.expect_value("begin")
        self.parse_I()
        self.expect_value("end")
        self.expect_value(".")
    # N -> identifier
    def parse_N(self):
        self.record("N -> identifier")
        self.expect_name()
    # V -> variable M ; | epsilon
    def parse_V(self):
        if self.match_value("variable"):
            self.record("V -> variable M ;")
            self.advance()
            self.parse_M()
            self.expect_value(";")
        else:
            self.record("V -> epsilon")
    # M -> N Y M'
    def parse_M(self):
        self.record("M -> N Y M'")
        self.parse_N()
        self.parse_Y()
        self.parse_M_prime()
    # M' -> , M | epsilon
    def parse_M_prime(self):
        if self.match_value(","):
            self.record("M' -> , M")
            self.advance()
            self.parse_M()
        else:
            self.record("M' -> epsilon")
    # Y -> integer | real | boolean | char
    def parse_Y(self):
        if self.value() in ("integer", "real", "boolean", "char"):
            self.record("Y -> " + self.value())
            self.advance()
        else:
            self.error("Expected a variable type")
    # K -> constant Q ; | epsilon
    def parse_K(self):
        if self.match_value("constant"):
            self.record("K -> constant Q ;")
            self.advance()
            self.parse_Q()
            self.expect_value(";")
        else:
            self.record("K -> epsilon")
    # Q -> N = F Q'
    def parse_Q(self):
            self.record("Q -> N = F Q'")
            self.parse_N()
            self.expect_value("=")
            self.parse_F()
            self.parse_Q_prime()
    def parse_Q_prime(self):
        if  self.match_value(","):
            self.record("Q' -> , Q")
            self.advance()
            self.parse_Q()
        else:
            self.record("Q' -> epsilon")
    def parse_F(self):
        self.record("F -> T G | H")
        if  self.is_number():
            self.parse_T()
            self.parse_G()
        else:
            self.parse_H()
    def parse_H(self):
        self.record("H -> string")
        if self.current() is not None and self.kind() == "String":
           self.advance()
        else:
           self.error("Expected a string")
    # T -> constant
    def parse_T(self):
        self.record("T -> constant")
        self.expect_number()
    # G -> . T | epsilon
    def parse_G(self):
        if self.match_value("."):
            self.record("G -> . T")
            self.advance()
            self.parse_T()
        else:
            self.record("G -> epsilon")
    # I -> N = Z ; I | for N = T , T do I ; I | epsilon
    def parse_I(self):
        if self.is_name():
            self.record("I -> N = Z ; I")
            self.parse_N()
            self.expect_value("=")
            self.parse_Z()
            self.expect_value(";")
            self.parse_I()
        elif self.match_value("for"):
            self.record("I -> for N = T , T do I ; I")
            self.advance()
            self.parse_N()
            self.expect_value("=")
            self.parse_T()
            self.expect_value(",")
            self.parse_T()
            self.expect_value("do")
            self.parse_I()
            self.expect_value(";")
            self.parse_I()
        else:
            self.record("I -> epsilon")
    # Z -> P Z'
    def parse_Z(self):
        self.record("Z -> P Z'")
        self.parse_P()
        self.parse_Z_prime()
    # Z' -> or P Z' | and P Z' | epsilon
    def parse_Z_prime(self):
        if self.match_value("or"):
            self.record("Z' -> or P Z'")
            self.advance()
            self.parse_P()
            self.parse_Z_prime()
        elif self.match_value("and"):
            self.record("Z' -> and P Z'")
            self.advance()
            self.parse_P()
            self.parse_Z_prime()
        else:
            self.record("Z' -> epsilon")
    # P -> not P | E R
    def parse_P(self):
        if self.match_value("not"):
            self.record("P -> not P")
            self.advance()
            self.parse_P()
        else:
            self.record("P -> E R")
            self.parse_E()
            self.parse_R()
    # R -> O E | epsilon
    def parse_R(self):
        if self.value() in ("=", "<>", "<", ">", "<=", ">="):
            self.record("R -> O E")
            self.parse_O()
            self.parse_E()
        else:
            self.record("R -> epsilon")
    # O -> comparison operator
    def parse_O(self):
        self.record("O -> comparison operator")
        if self.value() in ("=", "<>", "<", ">", "<=", ">="):
            self.advance()
        else:
            self.error("Expected a comparison operator")
    # E -> U E'
    def parse_E(self):
        self.record("E -> U E'")
        self.parse_U()
        self.parse_E_prime()
    # E' -> + U E' | - U E' | * U E' | / U E' | epsilon
    def parse_E_prime(self):
        if self.value() in ("+", "-", "*", "/"):
            operator = self.value()
            self.record("E' -> " + operator + " U E'")
            self.advance()
            self.parse_U()
            self.parse_E_prime()
        else:
            self.record("E' -> epsilon")
    # U -> ( Z ) | N | F
    def parse_U(self):
        if self.match_value("("):
            self.record("U -> ( Z )")
            self.advance()
            self.parse_Z()
            self.expect_value(")")
        elif self.is_name():
            self.record("U -> N")
            self.parse_N()
        else:
            self.record("U -> F")
            self.parse_F()
def parse_source_file(source_file, rules_file):
    parser = None
    try:
        with open(source_file, "r", encoding="utf-8") as file:
            source = file.read()
        tokens = tokenize(source)
        parser = Parser(tokens)
        rules = parser.parse()
        with open(rules_file, "w", encoding="utf-8") as file:
            for rule in rules:
                file.write(rule + "\n")
            file.write("\nProgram accepted.\n")
        return True
    except (ParserError, OSError) as exc:
        with open(rules_file, "w", encoding="utf-8") as file:
            if parser is not None:
                for rule in parser.rules:
                    file.write(rule + "\n")
            file.write("\nProgram rejected.\n")
            file.write(str(exc) + "\n")
        raise
