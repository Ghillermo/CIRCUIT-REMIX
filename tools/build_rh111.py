"""Circuit Rhythm 5706 - RH111 (MIT): RH110 + the FM page's algorithm list on pad 8 (fm8page OPT p8alg; CIRCUIT-HACKS' Alpha 7.09,
fm8ui.use_p8alg; docs/PRUEBA_RH111.md): pad 8 held = the 56 algorithms (▼ / ▲ its pages, a pad picks), Shift + pad 8 held = the 24
instruments (as pad 8 was), Shift + pad 7 = nothing; while a list shows, pads 1-8 do nothing underneath."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh110  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH111"


def build(name=NAME, **kw):
    with rhbuild.options(p8alg=True):
        return build_rh110.build(name, **kw)


if __name__ == "__main__":
    build().finish()
