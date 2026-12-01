"""Circuit Rhythm 5706 - RH124 (MIT): RH123 + vsel OPT pgclear (CIRCUIT-HACKS' C2; docs/PENDIENTES_HACKS.md n.º 33, docs/PRUEBA_RH124.md):
in the track menu, Clear held + a page pad = that page shown and its knobs back to their defaults (each page's own Clear + knob): pad 2 / 3
/ 5 on a granular / VA / FM track, pad 10 (Stock+) on any."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh123  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH124"


def build(name=NAME, **kw):
    with rhbuild.options(pgclear=True):
        return build_rh123.build(name, **kw)


if __name__ == "__main__":
    build().finish()
