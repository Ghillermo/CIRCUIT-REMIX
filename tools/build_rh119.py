"""Circuit Rhythm 5706 - RH119 (MIT): RH118 + paintguard OPT pgfreeze (CIRCUIT-HACKS' paintguard FREEZE, Beta 5.65; docs/PENDIENTES_HACKS.md
n.º 16, docs/PRUEBA_RH119.md): when a painter guard skips (a probability byte > 15, a velocity > 127), the black box's record is frozen once
(as a capture by hand: no restart, no Save flashing) with the tag and the byte, for the computer to read."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh118  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH119"


def build(name=NAME, **kw):
    with rhbuild.options(pgfreeze=True):
        return build_rh118.build(name, **kw)


if __name__ == "__main__":
    build().finish()
