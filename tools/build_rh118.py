"""Circuit Rhythm 5706 - RH118 (MIT): RH117 + poly0 / vmode0 OPT polygain (CIRCUIT-HACKS' Beta 3.42 chords; docs/PENDIENTES_HACKS.md
n.º 5, docs/PRUEBA_RH118.md): a poly track's sum is turned down by how many of its voices sound (1-2 as they are, 3 x 0.82, 4 x 0.71),
as the unison already was, so chords no longer clip."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh117  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH118"


def build(name=NAME, **kw):
    with rhbuild.options(polygain=True):
        return build_rh117.build(name, **kw)


if __name__ == "__main__":
    build().finish()
