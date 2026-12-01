"""Circuit Rhythm 5706 - RH126 (MIT): RH125 + rpatch OPT listen (CIRCUIT-HACKS' A16, Betas 5.25-5.26; docs/PENDIENTES_HACKS.md n.º 4,
docs/PRUEBA_RH126.md): a patch or starter loaded from the list plays the track's tonic while its pad is held."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh125  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH126"


def build(name=NAME, **kw):
    with rhbuild.options(listen=True):
        return build_rh125.build(name, **kw)


if __name__ == "__main__":
    build().finish()
