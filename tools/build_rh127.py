"""Circuit Rhythm 5706 - RH127 (MIT): RH126 with more flash (docs/PRUEBA_RH127.md): OPT cave4, the cave's modules word-aligned (16 before)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh126  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH127"


def build(name=NAME, **kw):
    with rhbuild.options(compact=True, cave4=True):
        return build_rh126.build(name, **kw)


if __name__ == "__main__":
    build().finish()
