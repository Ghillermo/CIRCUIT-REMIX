"""Circuit Rhythm 5706 - RH110 (MIT): RH109 + the Velocity view's bar painter kept inside its 16 pads (paintguard OPT velguard; the second half
of CIRCUIT-HACKS' Beta 5.65 paintguard, its 5.63 crash: a step velocity of 128 or more drew past the bar's 16 LEDs into the next object;
docs/PRUEBA_RH110.md)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh109  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH110"


def build(name=NAME, **kw):
    with rhbuild.options(velguard=True):
        return build_rh109.build(name, **kw)


if __name__ == "__main__":
    build().finish()
