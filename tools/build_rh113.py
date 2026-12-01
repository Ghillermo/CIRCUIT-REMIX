"""Circuit Rhythm 5706 - RH113 (MIT): RH112 + the FX sequencer's mute step (fxseq / drybus OPT fxmute; CIRCUIT-HACKS' Beta 5.64 / Alpha 7.08;
docs/PRUEBA_RH113.md): Clear + an empty step pad in an FX track's sample view = a step that silences the whole master for its gate."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh112  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH113"


def build(name=NAME, **kw):
    with rhbuild.options(fxmute=True):
        return build_rh112.build(name, **kw)


if __name__ == "__main__":
    build().finish()
