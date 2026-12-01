"""Circuit Rhythm 5706 - RH117 (MIT): RH116 + sp0 OPT foldlim (CIRCUIT-HACKS' use_foldlim, Beta 3.35; docs/PENDIENTES_HACKS.md n.º 6,
docs/PRUEBA_RH117.md): Stock+'s fold waveshaper on granular / synth tracks drives at most 1 + 3 000 Hz / f (f from the track's pitch in
core 0, once per block), so high notes do not alias."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh116  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH117"


def build(name=NAME, **kw):
    with rhbuild.options(foldlim=True):
        return build_rh116.build(name, **kw)


if __name__ == "__main__":
    build().finish()
