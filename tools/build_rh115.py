"""Circuit Rhythm 5706 - RH115 (MIT): RH114 + Sample Rec -> a track's loop (tools/srloop.py, OPT srloop; docs/PRUEBA_RH115.md): in the Sample Rec
view, Duplicate + a track button = the target track (its button blinks yellow), Clear = none; a recording made with a target overwrites the
pattern edited on that track: the new sample on step 1 (its sample flip), the track in one-shot; with Fixed Recording, the pattern's length =
the recording's (½, 1, 2 or 4 bars; 1/16, or 1/8 for 4 bars, when the pattern's sync rate would need more than 32 steps)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh114  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH115"


def build(name=NAME, **kw):
    with rhbuild.options(srloop=True):
        return build_rh114.build(name, **kw)


if __name__ == "__main__":
    build().finish()
