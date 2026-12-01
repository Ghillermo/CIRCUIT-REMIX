"""Circuit Rhythm 5706 - RH133 (MIT): RH132 + vlim, a voice limiter on DSP core 0's time (CIRCUIT-HACKS' vguard of Beta 3.42;
docs/PENDIENTES_HACKS.md n.º 11, docs/PRUEBA_RH133.md): when core 0 runs out of time a released (or, in unison / a latched chord, the oldest
held) voice of a poly / unison synth track is faded out, then the track is capped until there is room again."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh132  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH133"


def build(name=NAME, **kw):
    with rhbuild.options(vlim=True):
        return build_rh132.build(name, **kw)


if __name__ == "__main__":
    build().finish()
