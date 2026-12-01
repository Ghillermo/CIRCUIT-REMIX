"""Circuit Rhythm 5706 - RH120 (MIT): RH119 + fxkeys OPT mfbyp (CIRCUIT-HACKS' mfbyp, Beta 3.3; docs/PENDIENTES_HACKS.md n.º 7,
docs/PRUEBA_RH120.md): in the FX view, Shift + pad 25 = the master filter off (its position kept, the filter at the centre) / on (back)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh119  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH120"


def build(name=NAME, **kw):
    with rhbuild.options(mfbyp=True):
        return build_rh119.build(name, **kw)


if __name__ == "__main__":
    build().finish()
