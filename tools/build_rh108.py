"""Circuit Rhythm 5706 - RH108 (MIT): RH107 + tools/patrest.py (CIRCUIT-HACKS' patrev of Beta 5.60; docs/PRUEBA_RH108.md): Clear + Duplicate
in a track view asks (Duplicate blinks white), Clear + Duplicate again = the pattern on the screen read back from the project's file on the
card.  OPT patrest: build_rh99 adds it before ledslim (its LED head)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh107  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH108"


def build(name=NAME, **kw):
    with rhbuild.options(patrest=True):
        return build_rh107.build(name, **kw)


if __name__ == "__main__":
    build().finish()
