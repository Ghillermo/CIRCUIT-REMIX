"""Circuit Rhythm 5706 - RH128 (MIT): RH127 + cscale OPT janko (CIRCUIT-HACKS' janko, Beta 3.20 / 3.39; docs/PENDIENTES_HACKS.md n.º 20,
docs/PRUEBA_RH128.md): the custom scale editor's pad 8 = the Jankó keyboard of the track (rows in pairs an octave apart, the row above a
semitone lower, a whole tone a column), saved with the project in bit 0 of the track's scale bytes."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh127  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH128"


def build(name=NAME, **kw):
    with rhbuild.options(janko=True):
        return build_rh127.build(name, **kw)


if __name__ == "__main__":
    build().finish()
