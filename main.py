"""
Main program: imports the submitted scanner without modifying it.
The scanner's existing final lines generate the two token files automatically.
Then this file sends those token files to the recursive-descent parser.
"""

import scanner  # Runs the scanner's existing correct/incorrect test calls.
from parser import parse_token_file, ParserError


def check_program(token_file, error_file, label):
    try:
        with open(error_file, "r", encoding="utf-8") as file:
            lexical_errors = file.read()

        if "No errors found" not in lexical_errors:
            print(f"\n{label}: lexical errors found.")
            print(f"Check {error_file}")
            return

        parse_token_file(token_file)
        print(f"\n{label}: Program accepted (no syntax errors).")

    except ParserError as exc:
        print(f"\n{label}: Syntax error.")
        print(exc)

    except FileNotFoundError as exc:
        print(f"\nMissing generated file: {exc.filename}")
        print("Check that the source files and scanner.py are in the same folder.")


def main():
    check_program(
        "Scanner1_tokens.txt",
        "Scanner1_errors.txt",
        "Correct program"
    )

    check_program(
        "Scanner2_tokens.txt",
        "Scanner2_errors.txt",
        "Incorrect program"
    )


if __name__ == "__main__":
    main()

