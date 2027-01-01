"""
Runs the existing scanner, then passes its generated token file to the parser.

Keep scanner.py in the same folder as this file.
"""

from pathlib import Path

from scanner import analyze_file
from parser import parse_token_file, ParserError


def main():
    source_file = input("Enter source file name: ").strip()
    if not source_file:
        print("No source file was provided.")
        return

    source_path = Path(source_file)
    if not source_path.is_file():
        print(f"Source file not found: {source_file}")
        return

    token_file = source_path.stem + "_tokens.txt"
    error_file = source_path.stem + "_errors.txt"

    # Scanner creates both output files automatically.
    analyze_file(str(source_path), token_file, error_file)

    # Do not run the parser if the scanner found lexical errors.
    error_text = Path(error_file).read_text(encoding="utf-8")
    if "No errors found" not in error_text:
        print("\nLexical errors were found. Parsing was stopped.")
        print(f"See: {error_file}")
        return

    try:
        parse_token_file(token_file)
        print("\nProgram accepted: no syntax errors found.")
    except ParserError as exc:
        print(f"\n{exc}")


if __name__ == "__main__":
    main()
