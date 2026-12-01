"""Circuit Rhythm 5706 - RH105 (MIT): RH104 with more flash room (the user, 2026-11-20: «Flash helpers first», «make them work on Rhythm,
not necessarily a direct port»; tools/outline.py):
  * OPT outline: the compact assembler drops `cmp r0, #0` after a call to one of our getters that returns Z = (r0 == 0) when only eq / ne
    read it (outline.zcheck proves each getter on the final image), and folds the other repeated call idioms into shared helpers;
  * OPT zret: c_rst, c_cishift, c_spshift and c_syb end with that compare.
outline goes last (its helpers after everything; it points the folded calls at them)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh104  # noqa: E402
import outline  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH105"


def build(name=NAME, **kw):
    with rhbuild.options(outline=True, zret=True):
        b = build_rh104.build(name, **kw)
        if rhbuild.OPT.get("arptime"):                                    # (RH109) the Main loop's head (drumarp schedules)
            import arptime
            b.add("arptime", arptime)
        if rhbuild.OPT.get("arpmute"):                                    # (RH116) the players' muted branch (drumarp's c_daarp)
            import arpmute
            b.add("arpmute", arpmute)
        if rhbuild.OPT.get("extstep"):                                    # (RH129) the MIDI-in note-on's outermost head (after arpext)
            import extstep
            b.add("extstep", extstep)
        if rhbuild.OPT.get("vlim"):                                       # (RH133) the voice limiter (esel's stubs in c_esos2)
            import vlim
            b.add("vlim", vlim)
        if rhbuild.OPT.get("icon"):                                       # (RD53, diagnostic) the instruction cache on
            import icon
            b.add("icon", icon)
        b.add("outline", outline)
    return b


if __name__ == "__main__":
    build().finish()
