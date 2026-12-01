"""Circuit Rhythm 5706 - RH107 (MIT): RH106 + more from CIRCUIT-HACKS (the user, 2026-11-21: «keep working on the ports, don't stop»;
docs/PRUEBA_RH107.md):
  * OPT rangefix (patchain; Hacks' use_rangefix of Alpha 7.16 / RC4.21, the cause of its Beta 5.63 crash): c_pcnext never answers a pattern
    outside 0..7: a track left outside its chain (a rule's jump, a mutate list, with the rules or the lists switched off meanwhile) took
    «current + 1», pattern 8 from pattern 7;
  * OPT pqexp (pkdel; Hacks' use_pqexp of Alpha 7.12): the pack delete's question expires in any view;
  * OPT bb2 (blackbox): the fixes of the review of 2026-11-22 (a stall that ends refreshes the LED reference, a fault during a stall in course
    is captured, stack copies up to the end of RAM, a boot with nothing frozen empties the breadcrumbs).
Hacks' mfxhold (Mixer held = the other view until let go) is not needed on the Rhythm: the stock does it (a 333 ms timer in 0x0803DEBC,
the return 0x0803DF08 on the release)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh106  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH107"


def build(name=NAME, **kw):
    with rhbuild.options(rangefix=True, pqexp=True, bb2=True):
        return build_rh106.build(name, **kw)


if __name__ == "__main__":
    build().finish()
