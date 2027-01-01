
import scanner
from parser import parse_token_file, ParserError


def check_program(token_file, error_file, rules_file, label):

    try:
        # Check Scanner errors
        with open(error_file, "r", encoding="utf-8") as file:
            lexical_errors = file.read()

        if "No errors found" not in lexical_errors:
            print(f"\n{label}: Lexical errors found.")
            print(f"Check {error_file}")

            with open(rules_file, "w", encoding="utf-8") as file:
                file.write("Parsing not performed.\n")
                file.write("Lexical errors were found:\n\n")
                file.write(lexical_errors)

            return

        # Run Parser and save the grammar rules
        parse_token_file(token_file, rules_file)

        print(f"\n{label}: Program accepted.")
        print(f"Rules saved in {rules_file}")

    except ParserError as exc:
        print(f"\n{label}: Syntax error.")
        print(exc)
        print(f"Rules saved in {rules_file}")

    except FileNotFoundError as exc:
        print(f"\nMissing file: {exc.filename}")


def main():

    check_program(
        "Scanner1_tokens.txt",
        "Scanner1_errors.txt",
        "parser_correct_rules.txt",
        "Correct program"
    )

    check_program(
        "Scanner2_tokens.txt",
        "Scanner2_errors.txt",
        "parser_incorrect_rules.txt",
        "Incorrect program"
    )


if __name__ == "__main__":
    main()

