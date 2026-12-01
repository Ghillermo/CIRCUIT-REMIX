"""Circuit Rhythm 5706 - RH114 (MIT): RH113 + Clear + track = the sound saved in the project (rpatch / projsnd OPT projclr; CIRCUIT-HACKS'
Alpha 7.22, projinit.use_clear; docs/PRUEBA_RH114.md): after a project load or a save, each engine track's sound (VA, granular, FM) is taken
again as its Clear + track reference; a preset chosen afterwards takes its place (RH90), until the next load or save."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh113  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH114"


def build(name=NAME, **kw):
    with rhbuild.options(projclr=True):
        return build_rh113.build(name, **kw)


if __name__ == "__main__":
    build().finish()
