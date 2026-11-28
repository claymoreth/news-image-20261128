#!/usr/bin/env python3
"""Entrypoint for the news-image-20261128 submission (v2, 7 REGIONS layout).

The finished front page lives next to this file as entry.png. This program
simply places an exact copy of that file at /output/entry.png, which is the
path the make.fun kit reads. It does no drawing, no fetching and no random
work, so the result is identical on every run.

Run from anywhere, for example:
    python3 main.py
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
TARGET_DIR = "/output"
TARGET = os.path.join(TARGET_DIR, "entry.png")


def main():
    if not os.path.isfile(SOURCE):
        print("entry.png is missing next to main.py", file=sys.stderr)
        return 1
    os.makedirs(TARGET_DIR, exist_ok=True)
    shutil.copyfile(SOURCE, TARGET)
    print("wrote", TARGET)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
