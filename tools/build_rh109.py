"""Circuit Rhythm 5706 - RH109 (MIT): RH108 + the arpeggiator in time (drumarp OPT arptime + tools/arptime.py; CIRCUIT-HACKS' arp.use_timed /
use_tmfix of Betas 5.61 / 5.62; docs/PRUEBA_RH109.md): a hit of the sample / note arpeggiator that falls between two micro steps of its
track plays at its own millisecond from the Main task's loop, instead of being skipped (the arpeggio played at half its rate or less when
its interval was not a whole number of micro steps)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh108  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH109"


def build(name=NAME, **kw):
    with rhbuild.options(arptime=True):
        return build_rh108.build(name, **kw)


if __name__ == "__main__":
    build().finish()
