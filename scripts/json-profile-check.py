"""Reject duplicate keys and non-standard JSON before the jq migrations read."""

import argparse
import json
import sys


def reject_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key!r}")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"non-finite number {value}")


def main(argv):
    parser = argparse.ArgumentParser(
        description="Validate a JSON profile before the jq migration runs.",
        allow_abbrev=False,
    )
    parser.add_argument("path")
    parser.add_argument(
        "--opencode",
        action="store_true",
        help="also require keybinds to be an object when present and non-null",
    )
    args = parser.parse_args(argv)

    try:
        with open(args.path, encoding="utf-8") as stream:
            document = json.load(
                stream,
                object_pairs_hook=reject_duplicates,
                parse_constant=reject_constant,
            )
    except (OSError, ValueError) as error:
        print(f"{args.path}: refusing migration: {error}", file=sys.stderr)
        return 1

    if not isinstance(document, dict):
        print(
            f"{args.path}: refusing migration: root must be a JSON object",
            file=sys.stderr,
        )
        return 1

    # Missing and null keybinds both mean {} to the existing jq filter.
    if args.opencode and "keybinds" in document:
        keybinds = document["keybinds"]
        if keybinds is not None and not isinstance(keybinds, dict):
            print(
                f"{args.path}: refusing migration: keybinds must be an object or null",
                file=sys.stderr,
            )
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
