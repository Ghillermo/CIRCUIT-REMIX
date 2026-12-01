"""Circuit Rhythm 5706 - RH116 (MIT): RH115 + three of CIRCUIT-HACKS' (the user, 2026-11-23: «keep with the ports»; docs/PENDIENTES_HACKS.md,
docs/PRUEBA_RH116.md):
  * tools/mixsolo.py (OPT mixsolo; Hacks' mixsolo v2): the Mixer's pad 16 held + track pads = solo, a tap = the mutes back / flip mode;
  * tools/arpmute.py + drumarp OPT arpmute (Hacks' arpmute): a held arpeggio goes on while its track is muted in the Mixer;
  * drumpat OPT rectrack (Hacks' stepmod.use_rectrack): with Record on, the dynamics of the probability view's mode 2 are written only into
    the track whose view is on the screen."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh115  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH116"


def build(name=NAME, **kw):
    with rhbuild.options(mixsolo=True, arpmute=True, rectrack=True):
        return build_rh115.build(name, **kw)


if __name__ == "__main__":
    build().finish()
