"""Circuit Rhythm 5706 - RH129 (MIT): RH128 + poly0 OPT idlfix (core 0's P:$126 called 6 words past IDL since RH118: the stock's
`jscs $1AE` never ran, the boot hung with a card in) + extstep (CIRCUIT-HACKS' extstep, SC54; docs/PENDIENTES_HACKS.md n.º 8, docs/PRUEBA_RH129.md):

a step held in a track view + a note from an external keyboard on that track's MIDI channel = the step's note (the stock's key-pad entry)."""

import sys

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_rh128  # noqa: E402

import rhbuild  # noqa: E402



NAME = "RH129"





def build(name=NAME, **kw):

    with rhbuild.options(extstep=True, idlfix=True):

        return build_rh128.build(name, **kw)





if __name__ == "__main__":

    build().finish()

