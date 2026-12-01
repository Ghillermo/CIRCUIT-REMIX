"""Circuit Rhythm 5706 - RH130 (MIT): RH129 + cueclk (CIRCUIT-HACKS' cueclk, SC48.1 / Beta 3.38; docs/PENDIENTES_HACKS.md n.º 9,
docs/PRUEBA_RH130.md): with the Mixer's cue mode on, the metronome's click (and the count-in's) only on the right output (the cue)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh129  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH130"


def build(name=NAME, **kw):
    with rhbuild.options(cueclk=True):
        return build_rh129.build(name, **kw)


if __name__ == "__main__":
    build().finish()
