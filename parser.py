
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.value = ""
        self.line = 1
        self.rules = []
        self.next = self.NextSymbol()

    def NextSymbol(self):
        if self.pos >= len(self.tokens):
            self.value = "$"
            return "$"

        self.value, kind, self.line = self.tokens[self.pos]
        self.pos += 1

        if kind in ("L_identifier", "C_identifier"):
            return "name"

        if kind == "Constant":
            return "number"

        if kind == "string":
            return "string"

        return self.value

    def error(self, expected):
        raise SyntaxError(
            f"Syntax error at line {self.line}: "
            f"expected {expected}, found {self.value}"
        )

    def match(self, expected):
        if self.next == expected:
            self.next = self.NextSymbol()
        else:
            self.error(expected)

    def match_identifier(self):
        if self.next == "name":
            self.next = self.NextSymbol()
        else:
            self.error("identifier")

    def match_number(self):
        if self.next == "number":
            self.next = self.NextSymbol()
        else:
            self.error("number")

    def rule(self, text):
        self.rules.append(text)

    # S -> program N . V K begin I end .
    def S(self):
        self.rule("S -> program N . V K begin I end .")
        self.match("program")
        self.N()
        self.match(".")
        self.V()
        self.K()
        self.match("begin")
        self.I()
        self.match("end")
        self.match(".")

    # N -> L N' | D B
    def N(self):
        self.rule("N -> L N' | D B")
        self.match_identifier()

    # T -> D T'
    def T(self):
        self.rule("T -> D T'")
        self.match_number()

    # V -> variable M ; | epsilon
    def V(self):
        if self.next == "variable":
            self.rule("V -> variable M ;")
            self.match("variable")
            self.M()
            self.match(";")
        else:
            self.rule("V -> epsilon")

    # M -> N Y M'
    def M(self):
        self.rule("M -> N Y M'")
        self.N()
        self.Y()
        self.M_prime()

    # M' -> , M | epsilon
    def M_prime(self):
        if self.next == ",":
            self.rule("M' -> , M")
            self.match(",")
            self.M()
        else:
            self.rule("M' -> epsilon")

    # Y -> integer | real | boolean | char
    def Y(self):
        if self.next in ("integer", "real", "boolean", "char"):
            self.rule("Y -> " + self.next)
            self.match(self.next)
        else:
            self.error("integer, real, boolean or char")

    # K -> constant Q ; | epsilon
    def K(self):
        if self.next == "constant":
            self.rule("K -> constant Q ;")
            self.match("constant")
            self.Q()
            self.match(";")
        else:
            self.rule("K -> epsilon")

    # Q -> N = F Q'
    def Q(self):
        self.rule("Q -> N = F Q'")
        self.N()
        self.match("=")
        self.F()
        self.Q_prime()

    # Q' -> , Q | epsilon
    def Q_prime(self):
        if self.next == ",":
            self.rule("Q' -> , Q")
            self.match(",")
            self.Q()
        else:
            self.rule("Q' -> epsilon")

    # F -> T G | ' H '
    def F(self):
        if self.next == "number":
            self.rule("F -> T G")
            self.T()
            self.G()
        elif self.next == "'":
            self.rule("F -> ' H '")
            self.match("'")
            self.H()
            self.match("'")
        else:
            self.error("number or string")

    # G -> . T | epsilon
    def G(self):
        if self.next == ".":
            self.rule("G -> . T")
            self.match(".")
            self.T()
        else:
            self.rule("G -> epsilon")

    # H -> string | epsilon
    def H(self):
        if self.next == "string":
            self.rule("H -> string")
            self.match("string")
        else:
            self.rule("H -> epsilon")

    # I -> N = Z ; I | for N = T , T do I ; I | epsilon
    def I(self):
        if self.next == "name":
            self.rule("I -> N = Z ; I")
            self.N()
            self.match("=")
            self.Z()
            self.match(";")
            self.I()

        elif self.next == "for":
            self.rule("I -> for N = T , T do I ; I")
            self.match("for")
            self.N()
            self.match("=")
            self.T()
            self.match(",")
            self.T()
            self.match("do")
            self.I()
            self.match(";")
            self.I()

        else:
            self.rule("I -> epsilon")

    # Z -> P Z'
    def Z(self):
        self.rule("Z -> P Z'")
        self.P()
        self.Z_prime()

    # Z' -> or P Z' | and P Z' | epsilon
    def Z_prime(self):
        if self.next == "or":
            self.rule("Z' -> or P Z'")
            self.match("or")
            self.P()
            self.Z_prime()

        elif self.next == "and":
            self.rule("Z' -> and P Z'")
            self.match("and")
            self.P()
            self.Z_prime()

        else:
            self.rule("Z' -> epsilon")

    # P -> not P | E R
    def P(self):
        if self.next == "not":
            self.rule("P -> not P")
            self.match("not")
            self.P()
        else:
            self.rule("P -> E R")
            self.E()
            self.R()

    # R -> O E | epsilon
    def R(self):
        if self.next in (">", "<", "="):
            self.rule("R -> O E")
            self.O()
            self.E()
        else:
            self.rule("R -> epsilon")

    # O -> > | < | =
    def O(self):
        if self.next in (">", "<", "="):
            self.rule("O -> " + self.next)
            self.match(self.next)
        else:
            self.error(">, < or =")

    # E -> U E'
    def E(self):
        self.rule("E -> U E'")
        self.U()
        self.E_prime()

    # E' -> + U E' | - U E' | * U E' | / U E' | epsilon
    def E_prime(self):
        if self.next in ("+", "-", "*", "/"):
            operator = self.next
            self.rule("E' -> " + operator + " U E'")
            self.match(operator)
            self.U()
            self.E_prime()
        else:
            self.rule("E' -> epsilon")

    # U -> ( Z ) | N | F
    def U(self):
        if self.next == "(":
            self.rule("U -> ( Z )")
            self.match("(")
            self.Z()
            self.match(")")

        elif self.next == "name":
            self.rule("U -> N")
            self.N()

        elif self.next == "number" or self.next == "'":
            self.rule("U -> F")
            self.F()

        else:
            self.error("identifier, number or (")

    def parse(self):
        self.S()

        if self.next != "$":
            self.error("end of file")

        return self.rules
