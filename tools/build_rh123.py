"""Circuit Rhythm 5706 - RH123 (MIT): RH122 without rdiag (the user, 2026-11-25: «1 AND 2»: the remote diagnostics out of the RH builds to
make room in the flash, as in the public alphas; the diagnostics stay in the RD builds).  Nothing else changes (docs/PRUEBA_RH123.md)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh122  # noqa: E402

NAME = "RH123"


def build(name=NAME, **kw):
    kw.setdefault("diag", False)
    return build_rh122.build(name, **kw)


if __name__ == "__main__":
    build().finish()
