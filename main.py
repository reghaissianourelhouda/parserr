from parser import parse_source_file, ParserError
def check_program(source_file, rules_file, label):
    print(f"\nChecking {label}...")
    try:
        parse_source_file(source_file, rules_file)
        print(f"{label}: Program accepted.")
        print(f"Rules saved in {rules_file}")
    except ParserError as exc:
        print(f"{label}: Program rejected.")
        print(exc)
        print(f"Rules saved in {rules_file}")
    except OSError as exc:
        print(f"File error: {exc}")
def main():
    check_program(
        "Parser1_correct.txt",
        "parser_correct_rules.txt",
        "Correct Parser program"
    )
    check_program(
        "Parser2_incorrect.txt",
        "parser_incorrect_rules.txt",
        "Incorrect Parser program"
    )
if __name__ == "__main__":
    main()
