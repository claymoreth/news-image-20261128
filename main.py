#!/usr/bin/env python3
"""Deliver the newspaper page to the grading output directory.

The finished 1024x1024 page is stored next to this script as
entry.png. The grader reads it from the literal path
/output/entry.png, so that is exactly where this script puts it.
The path is written out in full below on purpose: deriving it
from an environment variable would be wrong here, because in the
grading container that variable points at the read-only repo.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    target = "/output/entry.png"
    # Plain copy: the bytes at the destination match the repo file exactly.
    os.makedirs(os.path.dirname(target), exist_ok=True)
    shutil.copyfile(source, target)
    size = os.path.getsize(target)
    print(f"entry image written to {target} ({size} bytes)")


if __name__ == "__main__":
    main()
