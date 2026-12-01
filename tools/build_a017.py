"""Circuit Remix Alpha 0.17 (MIT): RH134 (no rdiag since RH123: no remote diagnostics, no memory reads or card writes over SysEx), under its
public name (the marker A0.17): Alpha 0.16 plus everything up to RH134 (RH105-RH134: more flash room, the black box (a crash record read by the
app), pattern restore from the card, the arpeggiator on time and while muted, the global macro view with its page 2, a mute step on the FX
track, Clear + track = the project's sound, Sample Rec to a track's loop, Mixer solo, Stock+'s fold limited by the note, louder chords,
the master filter bypass, Clear + page pad, Duplicate + knob to a lane, preview while a patch is held, the Jankó keyboard, external notes into
a held step, the cue click on the right, the Digitiser's throw and envelope, a PGM-seq track, the voice limiter; the boot loop of RH118-RH128
fixed before it).  Experimental."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rh134  # noqa: E402

NAME = "A0.17"


def build(name=NAME, **kw):
    return build_rh134.build(name, **kw)


if __name__ == "__main__":
    build().finish()
