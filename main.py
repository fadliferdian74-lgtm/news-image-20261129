"""news-image-20261129 entrypoint (Python 3.13, standard library only).

Copies the finished entry image (entry.png, built by build.py in this
session) beside this file to the output directory: /output/entry.png in the
grader, or $MAKEFUN_OUTPUT_DIR/entry.png when that variable is set.
Deterministic: a plain byte copy, so both runs write identical bytes.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    src = os.path.join(HERE, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print("wrote %s" % dst)


if __name__ == "__main__":
    sys.exit(main())
