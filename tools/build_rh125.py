"""Circuit Rhythm 5706 - RH125 (MIT): RH124 + modmx OPT dupknob (CIRCUIT-HACKS' Beta 5.58 / Alpha 7.13; docs/PENDIENTES_HACKS.md n.º 10,
docs/PRUEBA_RH125.md): Duplicate held + a knob of the Stock+ / Granular / Synth pages = its destination to an automation lane (its own, or
the highest free one), without recording."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh124  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH125"


def build(name=NAME, **kw):
    with rhbuild.options(dupknob=True):
        return build_rh124.build(name, **kw)


if __name__ == "__main__":
    build().finish()
