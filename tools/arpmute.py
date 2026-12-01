"""The sample / note arpeggio goes on while its track is muted in the Mixer (MIT; RH116; CIRCUIT-HACKS' arpmute of SC50.4 / RC4.06
and rollers.use_mute of SC43.7, for the Circuit Rhythm 5706's drumarp).

The stock (read in the image, run on the RAM dump): the players' listener 0x08055120 (slot 0 of their vtable 0x08068D24) runs, each sequencer
tick, first on the pulse store [player + 0x14] (0x080551DE: slot 1 for the tick's micro steps, the first with the gates' countdown) and then on
the store [player + 0x18] (0x0805518C / 0x0805526E): there p0 of the mute store [player + 0x28] (the bl at 0x08055176; cue.c_cumute heads it)
or the other flag r5 (bit 0 of p0 of [player + 0x20], p2 of the transport [player + 0x1C]) sends it to 0x0805518C, which only marks the
automation's last values unknown, instead of 0x0805526E (slot 4 at the step's start, the automation, slot 2 for the tick's micro steps).  So
drumarp's c_daplay (slot 2) never runs on a muted track: playing, the held arpeggio sounds its first (live) hit and stops.

Now the muted branch -> c_ammute: when r5 is clear (the mute alone) and drumarp's arpeggio runs on this track, the tick's micro steps (as
0x0805526E finds them: p0 / p1 / p2 of [player + 8], p1 of [player + 0x10], the table 0x0806651C, 0x0804AAF8) each go to drumarp's c_daarp
(c_daplay without its chain: no pattern hit, no drumpat); then the stock's muted branch.  The gates are counted down by slot 1, which the
mute does not skip.  The track's pattern stays silent; slot 4 and the automation stay skipped, as in the stock.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from thumb import (Asm, adds_imm8, adds_reg, b_cond, b_w, bl, cmp_imm, cmp_reg, h, ldr_imm, ldrb_imm, ldrb_reg, lsls_imm, mov_reg, movs_imm,  # noqa: E402
                   movt, movw, muls, pop_list, push_list, raw, subs_imm8)
import countin as CI  # noqa: E402
import drumarp as DA  # noqa: E402

MUTE_AT, MUTE_BACK = 0x0805518C, 0x08055192                  # the players' listener, its muted branch
MUTE_EXPECT = "movs r0, #0|add.w r1, r4, #0x3c"
MUTE_OLD = bytes.fromhex("002004f13c01")
TICK_TAB, MICRO_N = 0x0806651C, 0x0804AAF8                    # (rate x 24 + tick) -> the tick's first micro step (0xFF none); (tick, rate < 3) -> how many
GET = CI.PARAM_GET                                            # 0x0803FC58


def arm_code(base, L):
    a = Asm(base)
    E = a.emit

    def imm32(rd, v):
        E(movw, rd, v & 0xFFFF)
        E(movt, rd, (v >> 16) & 0xFFFF)

    # ---- c_ammute (in place of the muted branch's movs r0, #0; add.w r1, r4, #0x3c: r4 = the player, r5 = the tick's other flag; the
    #      listener's frame {r3, r4, r5, lr} on the stack); r0-r3 / r5 / lr free (the branch writes them before reading), r4 kept
    a.label("c_ammute")
    E(cmp_imm, 5, 0)
    E(b_cond, "am_x", "ne")                                               # not the mute alone (unmuted, slot 2 would not run either)
    E(push_list, [6, 7])
    E(bl, L["c_dast"])
    E(cmp_imm, 0, 0)
    E(b_cond, "am_y", "eq")
    E(ldrb_imm, 1, 0, DA.S_FL)
    E(lsls_imm, 1, 1, 31)
    E(b_cond, "am_y", "pl")                                               # no arpeggio
    E(ldrb_imm, 0, 0, DA.S_TRK)
    E(bl, L["c_daplr"])
    E(cmp_reg, 0, 4)
    E(b_cond, "am_y", "ne")                                               # another track's
    E(ldr_imm, 0, 4, 8)
    E(movs_imm, 1, 0)
    E(bl, GET)
    E(ldrb_imm, 6, 0, 0)                                                  # r6 = the pattern
    E(ldr_imm, 0, 4, 8)
    E(movs_imm, 1, 1)
    E(bl, GET)
    E(ldrb_imm, 7, 0, 0)                                                  # r7 = the step
    E(ldr_imm, 0, 4, 8)
    E(movs_imm, 1, 2)
    E(bl, GET)
    E(ldr_imm, 5, 0, 0)                                                   # r5 = the tick in the step
    E(ldr_imm, 0, 4, 0x10)
    E(movs_imm, 1, 1)
    E(bl, GET)
    E(ldrb_imm, 1, 0, 0)                                                  # r1 = the sync rate
    E(cmp_imm, 1, 7)
    E(b_cond, "am_y", "hi")
    E(cmp_imm, 5, 23)
    E(b_cond, "am_y", "hi")
    E(movs_imm, 2, 24)
    E(muls, 2, 1)
    imm32(3, TICK_TAB)
    E(adds_reg, 2, 2, 3)
    E(ldrb_reg, 3, 2, 5)                                                  # the tick's first micro step
    E(cmp_imm, 3, 0xFF)
    E(b_cond, "am_y", "eq")
    E(mov_reg, 0, 5)
    E(mov_reg, 5, 3)                                                      # r5 = the micro step
    E(movs_imm, 3, 1)
    E(cmp_imm, 1, 3)
    E(b_cond, "am_l", "hs")
    E(bl, MICRO_N)                                                        # (tick, rate) -> the micro steps of this tick
    E(mov_reg, 3, 0)
    E(cmp_imm, 3, 1)
    E(b_cond, "am_y", "lt")
    a.label("am_l")
    E(mov_reg, 0, 4)
    E(mov_reg, 1, 6)
    E(mov_reg, 2, 7)
    E(mov_reg, 6, 3)                                                      # r6 = how many
    E(mov_reg, 3, 5)
    a.label("am_k")
    E(bl, L["c_daarp"])                                                   # (player, pattern, step, micro step); it keeps r0-r7
    E(adds_imm8, 3, 1)
    E(subs_imm8, 6, 1)
    E(b_cond, "am_k", "ne")
    a.label("am_y")
    E(pop_list, [6, 7])
    a.label("am_x")
    E(raw, MUTE_OLD)                                                      # the stock's two instructions
    E(b_w, MUTE_BACK)
    return a.assemble()


def install(img, report, base_addr):
    """Append the code; the players' muted branch (0x0805518C, 6 B) -> c_ammute.  Needs drumarp's c_daarp (drumarp OPT arpmute)."""
    import rhbuild
    BASE = rhbuild.BASE
    lab = lambda m, k: int(report[m]["labels"][k], 16)                     # noqa: E731
    L = dict(c_dast=lab("drumarp", "c_dast"), c_daplr=lab("drumarp", "c_daplr"), c_daarp=lab("drumarp", "c_daarp"))
    code, labels = arm_code(base_addr, L)
    img += bytes([0xFF]) * (base_addr - BASE - len(img)) + code
    while len(img) % 4:
        img += bytes([0xFF])
    rhbuild.patch(img, MUTE_AT, MUTE_EXPECT, b_w(MUTE_AT, labels["c_ammute"]) + h(0xBF00))
    report["arpmute"] = dict(site=hex(MUTE_AT), labels={k: hex(v) for k, v in labels.items() if k.startswith("c_")})
    return labels, code
