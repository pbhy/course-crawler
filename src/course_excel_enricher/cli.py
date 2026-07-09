import argparse
from pathlib import Path

from .pipeline import default_output_path, enrich_workbook


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Batch enrich Canadian university course Excel files."
    )
    parser.add_argument(
        "--input",
        required=True,
        type=Path,
        help="Input .xlsx file or a directory containing .xlsx files.",
    )
    parser.add_argument(
        "--output-dir",
        required=True,
        type=Path,
        help="Directory where completed Excel files will be written.",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Do not fetch course websites; only transform input Excel fields.",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=15.0,
        help="Seconds to wait for each course page request.",
    )
    return parser.parse_args(argv)


def discover_input_files(input_path: Path) -> list[Path]:
    if input_path.is_file():
        return [input_path]
    if input_path.is_dir():
        return sorted(
            path
            for path in input_path.glob("*.xlsx")
            if not path.name.startswith("~$")
        )
    raise FileNotFoundError(f"Input path does not exist: {input_path}")


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    input_files = discover_input_files(args.input)
    if not input_files:
        print(f"No .xlsx files found in {args.input}")
        return 1

    args.output_dir.mkdir(parents=True, exist_ok=True)
    for input_file in input_files:
        output_path = default_output_path(input_file, args.output_dir)
        row_count, source_count = enrich_workbook(
            input_file,
            output_path,
            fetch_web=not args.offline,
            timeout=args.timeout,
        )
        print(
            f"Wrote {output_path} with {row_count} course rows "
            f"and {source_count} field source rows."
        )

    return 0
