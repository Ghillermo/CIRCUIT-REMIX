"""Circuit Rhythm 5706 - RH131 (MIT): RH130 + fxseq OPT digi (CIRCUIT-HACKS' C26 / D1; docs/PENDIENTES_HACKS.md n.º 34, docs/PRUEBA_RH131.md):
a held Digitiser slot of the Grid FX: K4 = a delay throw while it is on, K5 = an envelope of its amount (right decays it, left grows it)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh130  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH131"


def build(name=NAME, **kw):
    with rhbuild.options(digi=True):
        return build_rh130.build(name, **kw)


if __name__ == "__main__":
    build().finish()
