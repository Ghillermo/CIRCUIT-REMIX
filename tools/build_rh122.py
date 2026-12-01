"""Circuit Rhythm 5706 - RH122 (MIT): RH121 + OPT ledcurve (CIRCUIT-HACKS' sckn use_curve, RC4.07, and fxres use_v2, Beta 5.4;
docs/PENDIENTES_HACKS.md n.º 15, docs/PRUEBA_RH122.md): the Sidechain view's K1-K4 brightness = v x v / 128 (the presets apart); with Shift
in the FX view, ▼ / ▲ show how far the master filter's resonance can still go (bright, dim, off at the end)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh121  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH122"


def build(name=NAME, **kw):
    with rhbuild.options(ledcurve=True):
        return build_rh121.build(name, **kw)


if __name__ == "__main__":
    build().finish()
