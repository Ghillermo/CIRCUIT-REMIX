"""The probability view's painter kept inside its 16 pads (MIT; RH104; CIRCUIT-HACKS' paintguard of Beta 5.65, rewritten for the Circuit Rhythm
5706; the user, 2026-11-19: «keep porting Hacks fixes and features»).

The stock of the Rhythm (read in its image): the probability view's listener 0x0805761E(view) (slot 8 of its vtable 0x08067E6C, the word
0x08067E8C; drumpat's rowfix sits in front of it and calls it) repaints row 3 for the selected step (p1 of [[view + 0xC] + 0xC]) when it has a
hit (0x08054AE0): it lights pad k while k <= the step's probability byte (the byte step & 3 of p(8 + step / 4) of the steps' store [[view +
0xC]]; valid 0..7) into the view's 16 LEDs [[view + 4]], without a bound.  A byte of 16 or more writes past those 16 halfwords into what follows
(on the Tracks it was the next view's head, and the next commit that called it hung the unit: Hacks' Alpha 7).  Nothing of ours writes that
byte; the guard is for whatever does.
Ours: the painter's first instruction (`push.w {r4-r8, lr}`) -> c_pgg: the same byte read; above 15 the listener returns without painting,
else the stock's push and on.

OPT velguard (RH110; the second half of Hacks' Beta 5.65, its 5.63 crash): the Velocity view's bar has the same fault.  Its painter 0x08056B48
(r0 = the bar, r1 = the step: the step's velocity = the byte step & 3 of p(step / 4) of [bar + 0xC]) lights pad k while 8 (k + 1) - 1 < the
velocity (the 16th from 127) into the bar's 16 LEDs [[bar + 4]], without a bound: a velocity of 128 or more writes past them.  The 8 bars sit
at 0x2004BD98 + 0x4C t (vtable 0x08067F70; their listener 0x08056CC4, the second vtable's word 0x08067F78, ends `pop.w {r4, lr}; b painter`;
their constructor calls it at 0x08056AB0).  Ours: that tail -> `b.w c_vgp; nop` (c_vgp pops what the tail popped), the call -> `bl c_vg`;
c_vg reads the same byte: above 127 = back, nothing painted; else the stock painter.

OPT pgfreeze (RH119; Hacks' paintguard FREEZE, Beta 5.65): a skip freezes the black box's record once (when it holds none): c_pgfz(r0 = the
tag, 1 probability / 2 velocity; r1 = the byte it skipped) -> blackbox's c_bbfrz with the state FROZEN | MANUAL | 0x80 (MANUAL: no restart, no
Save flashing, as a capture by hand; 0x80 = a guard's), then the tag and the byte in STK1's first two words (over the stack copy's).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from thumb import (Asm, adds_imm8, adds_reg, b_cond, b_w, bl, cmp_imm, h, ldr_imm, ldr_sp, ldrb_imm, ldrb_reg, lsls_imm, lsrs_imm, mov_reg,  # noqa: E402
                   movs_imm, movt, movw, pop_list, push_list, raw, str_imm)
import countin as CI  # noqa: E402

PAINTER, BODY = 0x0805761E, 0x08057622
VPAINT = 0x08056B48                                           # (velguard) the Velocity view's bar painter
VB_TAIL = 0x08056CE0                                          # pop.w {r4, lr}; b VPAINT  (6 B)
VB_CTOR = 0x08056AB0                                          # bl VPAINT
MAXV = 127
MAXB = 15                                                     # the 16 LEDs: k = 0..byte
GET = CI.PARAM_GET


BBOK = BBFRZ = None                                           # (pgfreeze) blackbox's c_bbok / c_bbfrz, from the report


def arm_code(base):
    a = Asm(base)
    E = a.emit
    # ---- c_pgg (in place of the painter's push: r0 = the view): the selected step's probability byte; > 15: back, nothing painted
    a.label("c_pgg")
    E(push_list, [4, 5, 6], lr=True)
    E(mov_reg, 4, 0)
    E(ldr_imm, 0, 4, 0xC)
    E(ldr_imm, 0, 0, 0xC)
    E(movs_imm, 1, 1)
    E(bl, GET)
    E(ldrb_imm, 5, 0, 0)                                      # r5 = the selected step
    E(ldr_imm, 0, 4, 0xC)
    E(ldr_imm, 0, 0, 0)                                       # the steps' store
    E(lsrs_imm, 1, 5, 2)
    E(adds_imm8, 1, 8)
    E(bl, GET)
    E(ldr_imm, 0, 0, 0)
    E(lsls_imm, 1, 5, 30)
    E(lsrs_imm, 1, 1, 27)                                     # (step & 3) x 8
    E(raw, h(0x40C8))                                         # lsrs r0, r1
    E(raw, h(0xB2C0))                                         # uxtb r0, r0
    E(cmp_imm, 0, MAXB)
    E(b_cond, "pg_x", "hi")
    E(mov_reg, 0, 4)
    E(raw, h(0xE8BD) + h(0x4070))                             # pop.w {r4, r5, r6, lr}
    E(raw, h(0xE92D) + h(0x41F0))                             # push.w {r4, r5, r6, r7, r8, lr}: the stock's first
    E(b_w, BODY)
    a.label("pg_x")
    import rhbuild
    frz = rhbuild.OPT.get("pgfreeze")
    if frz:
        E(movs_imm, 1, 0); E(adds_reg, 1, 1, 0); E(movs_imm, 0, 1); E(bl, "c_pgfz")
    E(pop_list, [4, 5, 6], pc=True)
    if rhbuild.OPT.get("velguard"):
        # ---- c_vgp: the bar listener's tail (its pop.w {r4, lr} here); c_vg(r0 = the bar, r1 = the step): the velocity > 127 -> back
        a.label("c_vgp")
        E(raw, h(0xE8BD) + h(0x4010))                         # pop.w {r4, lr}
        a.label("c_vg")
        E(push_list, [0, 1, 4], lr=True)
        E(ldr_imm, 0, 0, 0xC)
        E(lsrs_imm, 1, 1, 2)
        E(bl, GET)
        E(ldr_sp, 1, 4)
        E(lsls_imm, 1, 1, 30)
        E(lsrs_imm, 1, 1, 30)                                 # step & 3
        E(ldrb_reg, 4, 0, 1)
        E(cmp_imm, 4, MAXV)
        E(b_cond, "vg_x", "hi")
        E(raw, h(0xE8BD) + h(0x4013))                         # pop.w {r0, r1, r4, lr}
        E(b_w, VPAINT)
        a.label("vg_x")
        if frz:
            E(mov_reg, 1, 4); E(movs_imm, 0, 2); E(bl, "c_pgfz")
        E(pop_list, [0, 1, 4], pc=True)
    if frz:
        import blackbox as BB
        a.label("c_pgfz")
        E(push_list, [0, 1, 4, 5], lr=True)
        E(bl, BBOK); E(b_cond, "fz_x", "eq")
        E(mov_reg, 4, 0)
        E(ldrb_imm, 0, 4, BB.O.ST); E(lsls_imm, 0, 0, 31); E(b_cond, "fz_x", "mi")          # a record already: kept
        E(movw, 5, BB.HAL_TICK & 0xFFFF); E(movt, 5, BB.HAL_TICK >> 16); E(ldr_imm, 5, 5, 0)
        E(movs_imm, 0, BB.ST_FROZEN | BB.ST_MANUAL | 0x80); E(bl, BBFRZ)
        E(movw, 0, BB.O.STK1); E(adds_reg, 0, 0, 4)
        E(ldr_sp, 1, 0); E(str_imm, 1, 0, 0); E(ldr_sp, 1, 4); E(str_imm, 1, 0, 4)
        a.label("fz_x")
        E(pop_list, [0, 1, 4, 5], pc=True)
    return a.assemble()


def install(img, report, base_addr):
    """Append the code; the painter's first instruction."""
    import rhbuild
    BASE = rhbuild.BASE
    global BBOK, BBFRZ
    if rhbuild.OPT.get("pgfreeze"):
        lb = report["blackbox"]["labels"]
        BBOK, BBFRZ = int(lb["c_bbok"], 16), int(lb["c_bbfrz"], 16)
    code, labels = arm_code(base_addr)
    img += bytes([0xFF]) * (base_addr - BASE - len(img)) + code
    while len(img) % 4:
        img += bytes([0xFF])
    rhbuild.patch(img, PAINTER, "push.w {r4, r5, r6, r7, r8, lr}", b_w(PAINTER, labels["c_pgg"]))
    if rhbuild.OPT.get("velguard"):
        from thumb import bl as bl_enc
        rhbuild.patch(img, VB_TAIL, f"pop.w {{r4, lr}}|b #{VPAINT:#x}", b_w(VB_TAIL, labels["c_vgp"]) + h(0xBF00))
        rhbuild.patch(img, VB_CTOR, f"bl #{VPAINT:#x}", bl_enc(VB_CTOR, labels["c_vg"]))
    report["paintguard"] = dict(labels={k: hex(v) for k, v in labels.items() if k.startswith("c_")})
    return labels, code
