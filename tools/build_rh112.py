"""Circuit Rhythm 5706 - RH112 (MIT): RH111 + the global macro view (tools/gmview.py, OPT gmview; CIRCUIT-HACKS' gmview of Alphas 7.16-7.18;
docs/PRUEBA_RH112.md): Mixer + Patterns = a view where each knob moves its knob, level, reverb and delay on the tracks linked to it (pads 1-32,
per project)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh111  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH112"


def build(name=NAME, **kw):
    with rhbuild.options(gmview=True):
        return build_rh111.build(name, **kw)


if __name__ == "__main__":
    build().finish()
