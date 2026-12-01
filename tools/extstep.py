"""An external keyboard's note into the held step (MIT; RH129; CIRCUIT-HACKS' extstep of SC54, docs/PENDIENTES_HACKS.md n.º 8: «holding a
step and playing notes on an external MIDI controller, saves the notes in the step the same way they do when you hold a step and play pads»).

The stock of the Rhythm (read in its image, run on the RAM dump):
  * a note on a track's MIDI channel reaches the MIDI-in listener's note-on, slot 0 of the vtable 0x080665E4 (this, id, note, velocity; id
    0x10 + t a track, 0xFE the drum map of channel 16), called by the parser at 0x0805B05E (arpext's c_axon heads it since RH46); the note is
    the raw MIDI note (the router 0x0803EC10 adds 12 on the way to the track: the keyboard's middle C = 72);
  * a step pad held in a track view writes the step into p1 of the store [nv + 0x78] (0xFF = none; the step view's press 0x0805CB04, its
    release 0x0805CCF0), nv = the track's Note view 0x2004A604 + 0x1B4 t (the same store in every track view of that track);
  * the Note view's key pads (its slot 0 0x0805D7A0) with a step held call 0x0805DF1A(nv, note): the note into the step's edit store, an
    empty step a hit (velocity 0x60, probability 7, the step's gate), the "edited while held" flags (the step's release keeps the hit) and the
    commit to the pattern.  Steps are mono: the last note wins.

Ours: the outermost head of the listener's note-on (c_esin, in front of arpext's): velocity > 0, a track id, note + 12 < 0x6F (the DSP
ignores higher notes), c_ciok, that track selected in its track views (c_spview), neither Clear nor Duplicate held (bits 23 / 24 of
[ctrl + 0xA0]), not an FX track (fxseq's c_fxis), a step held -> 0x0805DF1A(nv, note + 12); then the note goes on as before (it sounds,
through arpext's arpeggio when that is on).  The stock's key pad with the same note as the step deletes the hit (0x0805D812 -> 0x0805D876);
an external note never deletes.  No RAM, no LEDs, no DSP.  Setup's Note Rx (the stock) turns MIDI notes off as a whole.

Only external notes reach slot 0 with a track id: no module of ours calls the listener (gmmode uses 0xFE, drumarp / latch go through
0x08040778).  A future module that injects notes there must skip this head.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from thumb import (Asm, adds_imm8, adds_reg, b_cond, b_w, bl, cmp_imm, cmp_reg, ldr_imm, ldr_sp, ldrb_imm, lsls_imm, lsrs_imm, mov_reg,  # noqa: E402
                   movs_imm, movt, movw, muls, push_list, h, raw, subs_imm8)
import countin as CI  # noqa: E402

LIS_VT = 0x080665E4                                          # the MIDI-in listener's vtable, slot 0 = note-on
ADDNOTE = 0x0805DF1A                                         # (Note view, note): the held step's note (the key pads' entry)
NV0, NV_SZ = 0x2004A604, 0x1B4                               # the tracks' Note views
HELD = 0x78                                                  # [nv + 0x78] p1 = the held step (0xFF none)
CTRL = 0x200487C8
HELD_BTN = 0xA0                                              # [ctrl + 0xA0]: the held buttons (bit = id)
NOTE_MAX = 0x6F - 12                                         # raw notes from here up are not entered
GET = CI.PARAM_GET                                           # 0x0803FC58(store, i) -> &p_i


def arm_code(base, L, prev):
    a = Asm(base)
    E = a.emit

    def imm32(rd, v):
        E(movw, rd, v & 0xFFFF)
        E(movt, rd, (v >> 16) & 0xFFFF)

    # ---- c_esin (the listener's note-on: r0 this, r1 id, r2 note, r3 velocity); all registers as they came to the next head
    a.label("c_esin")
    E(cmp_imm, 3, 0)
    E(b_cond, "es_f", "eq")                                               # a note-off (velocity 0)
    E(cmp_imm, 2, NOTE_MAX)
    E(b_cond, "es_f", "hs")
    E(push_list, [0, 1, 2, 3, 4], lr=True)                                # [sp] this, + 4 id, + 8 note, + 12 velocity, + 16 r4
    E(mov_reg, 4, 1)
    E(subs_imm8, 4, 0x10)
    E(cmp_imm, 4, 7)
    E(b_cond, "es_p", "hi")                                               # not a track (the drum map's 0xFE, ...)
    E(bl, L["c_ciok"])
    E(cmp_imm, 0, 0)
    E(b_cond, "es_p", "eq")
    E(bl, L["c_spview"])
    E(cmp_reg, 0, 4)
    E(b_cond, "es_p", "ne")                                               # not this track's views on the screen
    imm32(0, CTRL + HELD_BTN)
    E(ldr_imm, 0, 0, 0)
    E(lsrs_imm, 0, 0, 23)
    E(lsls_imm, 0, 0, 30)
    E(b_cond, "es_p", "ne")                                               # Clear or Duplicate held
    E(mov_reg, 0, 4)
    E(bl, L["c_fxis"])
    E(cmp_imm, 0, 0)
    E(b_cond, "es_p", "ne")                                               # an FX track
    E(movw, 0, NV_SZ)
    E(muls, 4, 0)
    imm32(0, NV0)
    E(adds_reg, 4, 4, 0)                                                  # r4 = the track's Note view
    E(ldr_imm, 0, 4, HELD)
    E(movs_imm, 1, 1)
    E(bl, GET)
    E(ldrb_imm, 0, 0, 0)
    E(cmp_imm, 0, 0xFF)
    E(b_cond, "es_p", "eq")                                               # no step held
    E(mov_reg, 0, 4)
    E(ldr_sp, 1, 8)
    E(adds_imm8, 1, 12)
    E(bl, ADDNOTE)
    a.label("es_p")
    E(raw, h(0xE8BD) + h(0x401F))                                         # pop.w {r0-r4, lr}
    a.label("es_f")
    E(b_w, prev["on"])
    return a.assemble()


def install(img, report, base_addr):
    """Append the code; the listener's note-on (0x080665E4) -> c_esin, chaining to the word there (arpext's c_axon on the RH builds)."""
    import struct
    import rhbuild
    BASE = rhbuild.BASE
    lab = lambda m, k: int(report[m]["labels"][k], 16)                     # noqa: E731
    L = dict(c_ciok=lab("countin", "c_ciok"), c_spview=lab("stockplus", "c_spview"), c_fxis=lab("fxseq", "c_fxis"))
    prev = dict(on=struct.unpack_from("<I", img, LIS_VT - BASE)[0] & ~1)
    code, labels = arm_code(base_addr, L, prev)
    img += bytes([0xFF]) * (base_addr - BASE - len(img)) + code
    while len(img) % 4:
        img += bytes([0xFF])
    rhbuild.patch_word(img, LIS_VT, prev["on"] | 1, labels["c_esin"] | 1)
    report["extstep"] = dict(site=hex(LIS_VT), prev=hex(prev["on"]), labels={k: hex(v) for k, v in labels.items() if k.startswith("c_")})
    return labels, code
