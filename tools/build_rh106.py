"""Circuit Rhythm 5706 - RH106 (MIT): RH105 with a black box (the user, 2026-11-20: «Both»; CIRCUIT-HACKS' black box for the Rhythm,
tools/blackbox.py, docs/PRUEBA_RH106.md):
  * OPT blackbox: build_rh99 adds tools/blackbox.py before ledslim (its LED head is flattened with the others): breadcrumbs of the panel,
    a main-loop watchdog, a SysTick stall check, the faults, a record in the backup SRAM that survives the restart, read over USB;
  * OPT bbkeep: xlanes keeps its lanes in the backup SRAM's first 3 KB (16 slots instead of 21)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh105  # noqa: E402
import rhbuild  # noqa: E402

NAME = "RH106"


def build(name=NAME, **kw):
    with rhbuild.options(blackbox=True, bbkeep=True):
        return build_rh105.build(name, **kw)


if __name__ == "__main__":
    build().finish()
