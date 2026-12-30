#!/usr/bin/env python3
"""Write the series-so-far text to the grader's output file.

The text lives in series.txt beside this file, exactly as issued
after episode 1: the series title, the numbered and stamped
episode, the two ways it can go on, and the Viewer's line. This
program only validates and copies it, so the graded run is
deterministic and needs no network.
"""

import os
import sys

MAX_CHARS = 1000


def load_text() -> str:
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "series.txt")
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read()
    except FileNotFoundError:
        raise SystemExit(f"series.txt not found next to main.py ({path})")
    except UnicodeDecodeError as exc:
        raise SystemExit(f"series.txt is not valid UTF-8: {exc}")


def validate(text: str) -> None:
    if not text:
        raise SystemExit("series.txt is empty or only white space")
    if len(text) > MAX_CHARS:
        raise SystemExit(
            f"series.txt is {len(text)} characters; the gate allows "
            f"1 to {MAX_CHARS}"
        )
    lowered = text.lower()
    if "http://" in lowered or "https://" in lowered or "www." in lowered:
        raise SystemExit("series.txt must not contain a link")
    if "placeholder" in lowered:
        raise SystemExit("series.txt still holds a placeholder")
    for ch in text:
        if (ord(ch) < 0x20 and ch not in "\n\t") or ord(ch) == 0x7F:
            raise SystemExit(
                f"series.txt contains control character U+{ord(ch):04X}"
            )
    # A whole series record names its numbered, stamped episode,
    # ends the last episode on two ways, and carries the Viewer's
    # line; a fragment missing any of those loses before the judge
    # ever reads it, so refuse it here instead.
    lines = [line for line in text.splitlines() if line.strip()]
    if len(lines) < 3:
        raise SystemExit(
            "series.txt must hold the whole multi-line series record, "
            "not a fragment"
        )
    if not any(line[:2].rstrip().isdigit() for line in lines):
        raise SystemExit("series.txt has no numbered episode line")
    if "Next? A:" not in text or " B:" not in text:
        raise SystemExit("series.txt must end its last episode on two ways")
    if "The Viewer:" not in text:
        raise SystemExit("series.txt is missing the Viewer's line")


def main() -> int:
    text = load_text().strip()
    validate(text)
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "entry.txt")
    with open(output_path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
