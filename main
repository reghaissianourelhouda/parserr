
from scanner import analyze_source
from parser import Parser


def compile_source(source):
    # Lexical Analysis
    tokens, scanner_errors = analyze_source(source)

    if scanner_errors:
        print("Lexical Errors:")
        for error in scanner_errors:
            print(error)
        return

    print("Tokens:")
    for token in tokens:
        print(token)

    # Syntax Analysis
    print("\nSyntax Analysis:")

    try:
        parser = Parser(tokens)
        rules = parser.parse()

        print("The program is syntactically correct.")
        print("\nApplied Grammar Rules:")

        for rule in rules:
            print(rule)

    except SyntaxError as error:
        print(error)


def main():
    filename = input("Enter source file name: ")

    try:
        with open(filename, "r", encoding="utf-8") as file:
            source = file.read()

        compile_source(source)

    except FileNotFoundError:
        print("File not found:", filename)


if __name__ == "__main__":
    main()
