"""Circuit Rhythm 5706 - RH132 (MIT): RH131 + fxseq OPT pgmseq (CIRCUIT-HACKS' B8 / Beta 5.32; docs/PENDIENTES_HACKS.md n.º 32,
docs/PRUEBA_RH132.md): a PGM-seq track (Sample mode's selector pad 22) is silent and sends Program Change = the step's sample on its channel."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh131  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH132"


def build(name=NAME, **kw):
    with rhbuild.options(pgmseq=True):
        return build_rh131.build(name, **kw)


if __name__ == "__main__":
    build().finish()
