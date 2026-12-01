"""Circuit Rhythm 5706 - RH121 (MIT): RH120 + holes OPT holes2 (docs/PRUEBA_RH121.md): the modules put in the flash's holes with 4 B of
slack, word-aligned (before: 16 B, 16-byte aligned), about 200 B more free flash; nothing else changes."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh120  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH121"


def build(name=NAME, **kw):
    with rhbuild.options(holes2=True):
        return build_rh120.build(name, **kw)


if __name__ == "__main__":
    build().finish()
