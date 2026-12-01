"""Circuit Rhythm 5706 - RH134 (MIT): RH133 + the fixes of RH133 on the device (the user, 2026-12-01: «page two on global controls doesnt load.
FM patches cannot be preview listened»; docs/PRUEBA_RH134.md):
  * gmview OPT gmpage2: the global macro view's page 2 (CIRCUIT-HACKS' Alphas 7.46 / 7.47, never ported): Octave up / down = page 2 / 1, a grid
    column n = knob Kn = track n, rows = the track's low-pass, pan, slope, distortion;
  * rpatch OPT fmlisten: a sound loaded from the list plays its preview note once its words are on the DSP (an FM patch's ≈ 12 frames)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh133  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH134"


def build(name=NAME, **kw):
    with rhbuild.options(gmpage2=True, fmlisten=True):
        return build_rh133.build(name, **kw)


if __name__ == "__main__":
    build().finish()
