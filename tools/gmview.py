"""The global macro view (MIT; RH112; CIRCUIT-HACKS' gmview of Alphas 7.16-7.18 for the Circuit Rhythm 5706; the user there, 2026-11-20: «a new
page, "global macro view"» ... «the view (up+down) makes every knob adress their same position.  After touching a knob, an interface allow us to
select which tracks are adressed», then «Add level, reverb, delay»; here, 2026-11-21: «go»: the choices are ours, docs/PRUEBA_RH112.md).

  * Mixer + Patterns together (the second pressed while the first is held; Shift up, not in Setup, the panel not locked) = the view on / off.  The
    first button is the stock's (its view comes up underneath, its release as the stock has it); the second's press and release go nowhere.  The
    second held 500 ms or more: its release closes the view again (a tap = it stays, a hold = while held: docs/INTERFAZ.md rule 8).
  * On: Mixer or Patterns tapped alone = closed (swallowed: a Mixer press with the Mixer on the screen would switch the Grid FX); Duplicate does
    nothing (no mutate gestures under the view); Record, Play, Shift and Clear go on and the view stays; any other button closes it and is the
    stock's.
  * On: knob Kn (K1-K8) becomes the picked knob and sends the same event (knob, delta) to every target linked to it:
      - row 1 (pads 1-8): track t's own knob n (the container's knob sub-view [0x20048B9C + 0x1C4 + 4 t], its slot 4; the stock's page:
        Remix's own pages, Stock+, Granular, Synth / OSC, Envelope, FM, Matrix, are not reached), Shift = its fine step;
      - row 2 (pads 9-16): track t's Mixer level (0x0805F2F8(0x2004E180, t, delta), the Mixer's page p0 of the store at 0x2004E0F8 set to the
        levels in both copies for the call and put back);
      - rows 3 / 4 (pads 17-24 / 25-32): track t's reverb / delay send (the FX view's sub-views [0x2004DAA0 + 0x10] / [+ 0xC], slot 4).
    The stock's handlers record the automation and read Clear as they do (Clear + knob: their 40-click default / lane delete, on each target).
    Knob 9 (the master filter) and the view closed: the stock's.
  * On: pad 8 r + t toggles track t in row r of the picked knob (bright = linked); a pad pressed in the view is released in it.
  * LEDs (a head of the LED task, ledslim's shape; after the chain): pads in the stock's track colours (0x08062AB0: [1 + t] linked, [9 + t] not);
    a knob linked in any row = its first track's colour, bright on the picked knob, dim on the others; the picked knob unlinked = dim white;
    Mixer and Patterns white; kbright's overlay emptied (the knobs' values are not shown: Hacks' choice; docs/PRUEBA_RH112.md).
Saved with the project: the 32 masks (row 8 r + knob) in the spare bytes + 2 / + 3 of the track entries of scene records 13 and 14 (index 12, 13;
the stock writes only + 0 / + 1 of an entry, and its new session zeroes them), the mark 0xD9 and the sum ^ 0xA5 in scene 12's (index 11) track 1
entry; a wrong mark or sum = nothing linked, and the first toggle starts the block over.  Clear of mx64 (scenes 15 / 16), fxbyte (R + 0x42) and
mutate (+ 34 .. 39 of every scene).
RAM: rhstate "gmview" (8 B, polydiag's room; RD2 only): + 0 on, + 1 the picked knob, + 2 bits (0 Patterns held, 1 Mixer held, 2 / 3 their
release swallowed, 4 the chord's second held long), + 3 the chord's time (ms >> 4), + 4 the pads pressed in the view."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from thumb import (Asm, adds_imm8, adds_reg, b, b_cond, b_w, bics_reg, bl, blx_reg, cmp_imm, cmp_reg, eors_reg, h, ldr_imm, ldr_sp,  # noqa: E402
                   ldrb_imm, ldrb_reg, ldrh_reg, lsls_imm, lsls_reg, lsrs_imm, lsrs_reg, mov_reg, movs_imm, movt, movw, muls, orrs_reg,
                   pop_list, push_list, raw, str_imm, strb_imm, strh_reg, subs_imm8, tst_reg)
import countin as CI  # noqa: E402
import kbright as KB  # noqa: E402
import rhstate  # noqa: E402

PAT_BTN, MIX_BTN, DUP_BTN = 13, 14, 24
PASS = (16, 17, 23, 27)                                # Record, Play, Clear, Shift: the view stays
PAD_PRESS, PAD_REL = 0x0803D7FE, 0x0803D896
KNOB, KNOB_CONT, KNOB_HEAD = 0x0803DDE0, 0x0803DDE4, "push {r4, r5, r6, lr}|mov r4, r0"
CTRL = CI.CTRL
O_MODE, O_LOCK = 0x14, 0x8C                            # [ctrl + 0x14] p0 = the global mode (9 Setup); [ctrl + 0x8C] p0 bit 1 = locked
CONT, KSUB = 0x20048B9C, 0x1C4                         # the track container: its 8 knob sub-views
LEVEL_FN, LEVEL_OBJ, MIX_PAGE = 0x0805F2F8, 0x2004E180, 0x2004E0F8
FXV, FX_REV, FX_DLY = 0x2004DAA0, 0x10, 0xC
COLS = 0x08062AB0                                      # the stock's colour table (u16): [1 + t] a track's colour, [9 + t] its dim one
LED_KNOB0, LED_PAT, LED_MIX = 60, 45, 46
COL_WHITE, DIM_WHITE = 0x01, 0x09
REC = 0x2003C0CC                                       # the session record R; its scene records at R + 0x40 + 40 s
SC0 = 0x40
MARK_AT, SUM_AT, MASK_AT = 40 * 11 + 2, 40 * 11 + 3, 40 * 12 + 2
MARK = 0xD9
HOLD = 32                                              # 500 ms in units of 16 ms
O = rhstate.OFF["gmview"][0]
O_ON, O_LAST, O_BITS, O_T, O_PADS = 0, 1, 2, 3, 4
B_LONG = 16
OCT_DN, OCT_UP, LED_DN, LED_UP = 19, 20, 51, 52        # (gmpage2) the Octave buttons: page 1 / page 2
P2_KNOBS = (6, None, 3, 4)                             # (gmpage2) page 2's rows: the track's K7 (low-pass cutoff), its pan, K4 (slope), K5 (distortion)


def page2():
    """(RH134, OPT gmpage2; CIRCUIT-HACKS' Alphas 7.46 / 7.47, use_page2 / use_page2col; the user on RH133: «page two on global controls doesnt
    load»): in the view, Octave up (20) = page 2, Octave down (19) = page 1 (their presses and releases go nowhere; the lit one is the way to
    the other); opening the view = page 1.  Page 2 is a grid: column n = knob Kn = track n; row 1 (pads 1-8) the track's K7 (the low-pass
    cutoff), row 2 (9-16) its pan (the Mixer's pans page), row 3 (17-24) its K4 (the slope), row 4 (25-32) its K5 (the distortion); a pad
    lit (the track's colour; dim = off) = that knob moves that parameter; a tap toggles; a knob moves every lit row of its column at once and
    leaves page 1's picked knob alone.  The knobs in their tracks' colours.  The grid in RAM (P2 + 1..4, a byte a row), zeroed at each boot,
    kept across loads (as Hacks).  Our choice of rows: the Rhythm's stock knobs are K1 pitch, K2 start, K3 length, K4 slope, K5 distortion,
    K6 high-pass, K7 low-pass, K8 resonance (Hacks: K5 cutoff, pan, K3 envelope, K8 FX, the Tracks' synth macros)."""
    import rhbuild
    return bool(rhbuild.OPT.get("gmpage2"))


def p2_ram():
    """P2 (8 B in rhstate's second block, after vlim's VL): + 0 the page (0 / 1), + 1..4 the grid's rows (bit n = track n)"""
    import fxseq as FX
    import vlim
    p = FX.FXR + 568
    assert p >= vlim.VL + vlim.V_LEN and p + 8 <= FX.FXR + 776
    return p
B_SHUT = 32                                            # the view closed by one of the two, still held: the other's press = the chord's end
INV = {"eq": "ne", "ne": "eq", "lo": "hs", "hs": "lo", "mi": "pl", "pl": "mi", "hi": "ls", "ls": "hi"}
assert (O + O_PADS) % 4 == 0


def pushw(regs, lr=False): return h(0xE92D) + h(sum(1 << r for r in regs) | (1 << 14 if lr else 0))
def popw(regs, lr=False): return h(0xE8BD) + h(sum(1 << r for r in regs) | (1 << 14 if lr else 0))


def mask_off(i):
    """the byte of mask i (8 row + knob) from the scene records' start (R + 0x40)"""
    return MASK_AT + 40 * (i >> 4) + 4 * ((i & 15) >> 1) + (i & 1)


def arm_code(base, L, prev):
    P2 = page2()
    P2RAM = p2_ram() if P2 else 0
    a = Asm(base)
    E = a.emit
    zc = [0]
    RET = h(0x4770)

    def bc(target, cond):
        zc[0] += 1
        n = f"_g{zc[0]}"
        E(b_cond, n, INV[cond])
        E(b, target)
        a.label(n)

    def imm32(rd, v):
        E(movw, rd, v & 0xFFFF)
        E(movt, rd, (v >> 16) & 0xFFFF)

    # ---- c_gmst() -> r0 = our 8 B (0 before the stock is up or without our RAM); clobbers r1-r3
    a.label("c_gmst")
    E(push_list, [], lr=True)
    E(bl, L["c_ciok"])
    E(cmp_imm, 0, 0)
    E(b_cond, "st_x", "eq")
    E(bl, L["c_rst"])
    E(cmp_imm, 0, 0)
    E(b_cond, "st_x", "eq")
    E(adds_imm8, 0, O)
    a.label("st_x")
    E(pop_list, [], pc=True)

    # ---- c_gmp0(r0 = a store) -> r0 = the byte of its p0; clobbers r1-r3
    a.label("c_gmp0")
    E(push_list, [], lr=True)
    E(movs_imm, 1, 0)
    E(bl, CI.PARAM_GET)
    E(ldrb_imm, 0, 0, 0)
    E(pop_list, [], pc=True)

    # ---- c_gmlock() -> r0 = 1 when the panel is locked (bit 1 of p0 of [ctrl + 0x8C]); clobbers r1-r3
    a.label("c_gmlock")
    E(push_list, [], lr=True)
    imm32(0, CTRL + O_LOCK)
    E(ldr_imm, 0, 0, 0)
    E(bl, "c_gmp0")
    E(lsls_imm, 0, 0, 30)
    E(lsrs_imm, 0, 0, 31)
    E(pop_list, [], pc=True)

    # ---- c_gmon() -> r0 = our RAM when the view is on and the panel not locked, else 0; clobbers r1-r3
    a.label("c_gmon")
    E(push_list, [4], lr=True)
    E(bl, "c_gmst")
    E(mov_reg, 4, 0)
    E(cmp_imm, 4, 0)
    E(b_cond, "on_0", "eq")
    E(ldrb_imm, 0, 4, O_ON)
    E(cmp_imm, 0, 0)
    E(b_cond, "on_0", "eq")
    E(bl, "c_gmlock")
    E(cmp_imm, 0, 0)
    E(b_cond, "on_0", "ne")
    E(mov_reg, 0, 4)
    E(pop_list, [4], pc=True)
    a.label("on_0")
    E(movs_imm, 0, 0)
    E(pop_list, [4], pc=True)

    # ---- c_gmrec() -> r0 = the scene records (R + 0x40), 0 = no record; clobbers r1
    a.label("c_gmrec")
    imm32(0, REC)
    E(ldr_imm, 0, 0, 0)
    E(cmp_imm, 0, 0)
    E(b_cond, "rc_x", "eq")
    E(adds_imm8, 0, SC0)
    a.label("rc_x")
    E(raw, RET)

    # ---- c_gmaddr(r0 = i, r1 = the scene records) -> r0 = mask i's byte; clobbers r2, r3
    a.label("c_gmaddr")
    E(lsrs_imm, 2, 0, 4)
    E(movs_imm, 3, 40)
    E(muls, 2, 3)
    E(adds_reg, 2, 2, 1)
    E(lsls_imm, 3, 0, 28)
    E(lsrs_imm, 3, 3, 29)
    E(lsls_imm, 3, 3, 2)
    E(adds_reg, 2, 2, 3)
    E(lsls_imm, 3, 0, 31)
    E(lsrs_imm, 3, 3, 31)
    E(adds_reg, 2, 2, 3)
    E(movw, 3, MASK_AT)
    E(adds_reg, 0, 2, 3)
    E(raw, RET)

    # ---- c_gmsum(r0 = the scene records) -> r0 = the 32 masks' sum ^ 0xA5, a byte; clobbers r1-r3
    a.label("c_gmsum")
    E(push_list, [4, 5, 6], lr=True)
    E(mov_reg, 4, 0)
    E(movs_imm, 5, 0)
    E(movs_imm, 6, 0)
    a.label("su_l")
    E(mov_reg, 0, 6)
    E(mov_reg, 1, 4)
    E(bl, "c_gmaddr")
    E(ldrb_imm, 0, 0, 0)
    E(adds_reg, 5, 5, 0)
    E(adds_imm8, 6, 1)
    E(cmp_imm, 6, 32)
    E(b_cond, "su_l", "lo")
    E(movs_imm, 0, 0xA5)
    E(eors_reg, 0, 5)
    E(lsls_imm, 0, 0, 24)
    E(lsrs_imm, 0, 0, 24)
    E(pop_list, [4, 5, 6], pc=True)

    # ---- c_gmvalid() -> r0 = the scene records when the block is ours (its mark and sum), else 0; clobbers r1-r3
    a.label("c_gmvalid")
    E(push_list, [4], lr=True)
    E(bl, "c_gmrec")
    E(mov_reg, 4, 0)
    E(cmp_imm, 4, 0)
    E(b_cond, "va_0", "eq")
    E(movw, 1, MARK_AT)
    E(ldrb_reg, 0, 4, 1)
    E(cmp_imm, 0, MARK)
    E(b_cond, "va_0", "ne")
    E(mov_reg, 0, 4)
    E(bl, "c_gmsum")
    E(movw, 1, SUM_AT)
    E(ldrb_reg, 1, 4, 1)
    E(cmp_reg, 0, 1)
    E(b_cond, "va_0", "ne")
    E(mov_reg, 0, 4)
    E(pop_list, [4], pc=True)
    a.label("va_0")
    E(movs_imm, 0, 0)
    E(pop_list, [4], pc=True)

    # ---- c_gmtog(r0 = i, r1 = the track): its bit toggled (a block not ours: started over first), the mark and the sum written
    a.label("c_gmtog")
    E(push_list, [4, 5, 6, 7], lr=True)
    E(mov_reg, 6, 0)
    E(mov_reg, 7, 1)
    E(bl, "c_gmrec")
    E(mov_reg, 4, 0)
    E(cmp_imm, 4, 0)
    E(b_cond, "tg_x", "eq")
    E(bl, "c_gmvalid")
    E(cmp_imm, 0, 0)
    E(b_cond, "tg_t", "ne")
    E(movs_imm, 5, 0)                                                     # not ours: the 32 masks to 0
    a.label("tg_z")
    E(mov_reg, 0, 5)
    E(mov_reg, 1, 4)
    E(bl, "c_gmaddr")
    E(movs_imm, 1, 0)
    E(strb_imm, 1, 0, 0)
    E(adds_imm8, 5, 1)
    E(cmp_imm, 5, 32)
    E(b_cond, "tg_z", "lo")
    a.label("tg_t")
    E(mov_reg, 0, 6)
    E(mov_reg, 1, 4)
    E(bl, "c_gmaddr")
    E(ldrb_imm, 1, 0, 0)
    E(movs_imm, 2, 1)
    E(lsls_reg, 2, 7)
    E(eors_reg, 1, 2)
    E(strb_imm, 1, 0, 0)
    E(movw, 1, MARK_AT)
    E(movs_imm, 2, MARK)
    E(raw, h(0x5462))                                                     # strb r2, [r4, r1]
    E(mov_reg, 0, 4)
    E(bl, "c_gmsum")
    E(movw, 1, SUM_AT)
    E(raw, h(0x5460))                                                     # strb r0, [r4, r1]
    a.label("tg_x")
    E(pop_list, [4, 5, 6, 7], pc=True)

    # ---- c_gmguard() -> r0 = 1 when the view may open (Shift up, not Setup, not locked); clobbers r1-r3
    a.label("c_gmguard")
    E(push_list, [], lr=True)
    E(bl, L["c_cishift"])
    E(cmp_imm, 0, 0)
    E(b_cond, "gd_0", "ne")
    imm32(0, CTRL)
    E(ldr_imm, 0, 0, O_MODE)
    E(bl, "c_gmp0")
    E(cmp_imm, 0, 9)
    E(b_cond, "gd_0", "eq")
    E(bl, "c_gmlock")
    E(cmp_imm, 0, 0)
    E(b_cond, "gd_0", "ne")
    E(movs_imm, 0, 1)
    E(pop_list, [], pc=True)
    a.label("gd_0")
    E(movs_imm, 0, 0)
    E(pop_list, [], pc=True)

    # ---- c_gmnow() -> r0 = (the HAL tick >> 4) & 0xFF
    a.label("c_gmnow")
    imm32(0, CI.HAL_TICK)
    E(ldr_imm, 0, 0, 0)
    E(lsls_imm, 0, 0, 20)
    E(lsrs_imm, 0, 0, 24)
    E(raw, RET)

    # ---- c_gmbtn (the button press's entry: r0 = ctrl, r1 = id)
    a.label("c_gmbtn")
    E(push_list, [0, 1, 4, 5], lr=True)
    E(mov_reg, 5, 1)
    E(bl, "c_gmst")
    E(mov_reg, 4, 0)
    E(cmp_imm, 4, 0)
    bc("bt_p", "eq")
    E(mov_reg, 0, 5)
    E(subs_imm8, 0, PAT_BTN)
    E(cmp_imm, 0, 1)
    bc("bt_o", "hi")
    E(movs_imm, 1, 1)
    E(lsls_reg, 1, 0)                                                     # r1 = its bit (1 Patterns, 2 Mixer)
    E(movs_imm, 2, 3)
    E(eors_reg, 2, 1)                                                     # r2 = the other's
    E(ldrb_imm, 3, 4, O_BITS)
    E(tst_reg, 3, 2)
    E(b_cond, "bt_alone", "eq")
    # the chord (the other held)
    E(movs_imm, 0, B_SHUT)
    E(tst_reg, 3, 0)
    E(b_cond, "bt_ch", "eq")
    E(bics_reg, 3, 0)                                                     # the other closed the view: this press ends the chord, swallowed
    E(lsls_imm, 0, 1, 2)
    E(orrs_reg, 3, 0)
    E(strb_imm, 3, 4, O_BITS)
    E(b, "bt_x")
    a.label("bt_ch")
    E(ldrb_imm, 0, 4, O_ON)
    E(cmp_imm, 0, 0)
    E(b_cond, "bt_cl", "ne")                                              # on: closed
    E(push_list, [1, 2])
    E(bl, "c_gmguard")
    E(pop_list, [1, 2])
    E(cmp_imm, 0, 0)
    E(b_cond, "bt_alone", "eq")                                           # may not open: a press as any other
    E(movs_imm, 0, 0)
    a.label("bt_cl")
    E(movs_imm, 3, 1)
    E(eors_reg, 0, 3)
    E(strb_imm, 0, 4, O_ON)
    if P2:                                                                # (gmpage2) opened or closed: page 1
        imm32(0, P2RAM)
        E(movs_imm, 3, 0)
        E(strb_imm, 3, 0, 0)
    E(ldrb_imm, 3, 4, O_BITS)
    E(bics_reg, 3, 2)                                                     # the first one's release: the stock's, as it is
    E(movs_imm, 0, B_LONG)
    E(bics_reg, 3, 0)
    E(lsls_imm, 0, 1, 2)
    E(orrs_reg, 3, 0)                                                     # this one's release swallowed
    E(strb_imm, 3, 4, O_BITS)
    E(bl, "c_gmnow")
    E(strb_imm, 0, 4, O_T)
    E(b, "bt_x")
    a.label("bt_alone")                                                   # Patterns / Mixer alone
    E(ldrb_imm, 0, 4, O_ON)
    E(cmp_imm, 0, 0)
    E(b_cond, "bt_held", "eq")
    E(movs_imm, 0, 0)                                                     # on: closed, the press and its release swallowed; held (the other's
    E(strb_imm, 0, 4, O_ON)                                               #   press while this one is down: the chord's end, swallowed too)
    E(ldrb_imm, 3, 4, O_BITS)
    E(lsls_imm, 0, 1, 2)
    E(orrs_reg, 3, 0)
    E(orrs_reg, 3, 1)
    E(movs_imm, 0, B_SHUT)
    E(orrs_reg, 3, 0)
    E(strb_imm, 3, 4, O_BITS)
    E(b, "bt_x")
    a.label("bt_held")
    E(ldrb_imm, 3, 4, O_BITS)
    E(orrs_reg, 3, 1)
    E(strb_imm, 3, 4, O_BITS)
    E(b, "bt_p")
    a.label("bt_o")                                                       # another button
    E(ldrb_imm, 0, 4, O_ON)
    E(cmp_imm, 0, 0)
    bc("bt_p", "eq")
    if P2:                                                                # (gmpage2) Octave down / up = page 1 / 2, swallowed
        E(cmp_imm, 5, OCT_DN)
        E(b_cond, "bo_pg", "eq")
        E(cmp_imm, 5, OCT_UP)
        E(b_cond, "bo_n", "ne")
        a.label("bo_pg")
        imm32(0, P2RAM)
        E(mov_reg, 1, 5)
        E(subs_imm8, 1, OCT_DN)
        E(strb_imm, 1, 0, 0)
        E(b, "bt_x")
        a.label("bo_n")
    for k in PASS:
        E(cmp_imm, 5, k)
        bc("bt_p", "eq")
    E(cmp_imm, 5, DUP_BTN)
    E(b_cond, "bt_x", "eq")                                               # Duplicate: nothing
    E(movs_imm, 0, 0)
    E(strb_imm, 0, 4, O_ON)                                               # any other: closed, then the stock's
    a.label("bt_p")
    E(raw, popw([0, 1, 4, 5], lr=True))
    E(b_w, prev["btn"])
    a.label("bt_x")
    E(pop_list, [0, 1, 4, 5], pc=True)

    # ---- c_gmrel (the button release's entry: r0 = ctrl, r1 = id)
    a.label("c_gmrel")
    E(push_list, [0, 1, 4, 5], lr=True)
    E(mov_reg, 5, 1)
    E(bl, "c_gmst")
    E(mov_reg, 4, 0)
    E(cmp_imm, 4, 0)
    bc("rl_p", "eq")
    E(mov_reg, 0, 5)
    E(subs_imm8, 0, PAT_BTN)
    E(cmp_imm, 0, 1)
    bc("rl_o" if P2 else "rl_p", "hi")
    E(movs_imm, 1, 1)
    E(lsls_reg, 1, 0)                                                     # r1 = its bit
    E(ldrb_imm, 2, 4, O_BITS)
    E(lsls_imm, 0, 1, 2)
    E(tst_reg, 2, 0)
    E(b_cond, "rl_h", "eq")
    E(bics_reg, 2, 0)                                                     # swallowed: the chord's second (held long: the view off) or a close
    E(movs_imm, 0, B_LONG)
    E(tst_reg, 2, 0)
    E(b_cond, "rl_s", "eq")
    E(bics_reg, 2, 0)
    E(movs_imm, 0, 0)
    E(strb_imm, 0, 4, O_ON)
    a.label("rl_s")
    E(bics_reg, 2, 1)                                                     # its held bit and the closing mark go too
    E(movs_imm, 0, B_SHUT)
    E(bics_reg, 2, 0)
    E(strb_imm, 2, 4, O_BITS)
    E(pop_list, [0, 1, 4, 5], pc=True)
    a.label("rl_h")
    E(bics_reg, 2, 1)                                                     # held no more
    E(strb_imm, 2, 4, O_BITS)
    if P2:                                                                # (gmpage2) the view on: the Octave buttons' releases go nowhere
        E(b, "rl_p")
        a.label("rl_o")
        E(ldrb_imm, 0, 4, O_ON)
        E(cmp_imm, 0, 0)
        E(b_cond, "rl_p", "eq")
        E(cmp_imm, 5, OCT_DN)
        E(b_cond, "rl_sw", "eq")
        E(cmp_imm, 5, OCT_UP)
        E(b_cond, "rl_p", "ne")
        a.label("rl_sw")
        E(pop_list, [0, 1, 4, 5], pc=True)
    a.label("rl_p")
    E(raw, popw([0, 1, 4, 5], lr=True))
    E(b_w, prev["rel"])

    # ---- c_gmknob (the knob entry 0x0803DDE0: r0 = ctrl, r1 = knob, r2 = delta)
    a.label("c_gmknob")
    E(cmp_imm, 1, 8)
    bc("kn_q", "hs")
    E(push_list, [0, 1, 2, 4, 5, 6, 7], lr=True)
    E(bl, "c_gmon")
    E(cmp_imm, 0, 0)
    bc("kn_p", "eq")
    E(mov_reg, 4, 0)
    E(ldr_sp, 5, 4)                                                       # r5 = the knob
    if P2:                                                                # (gmpage2) page 2: the grid's column, page 1's pick left alone
        imm32(6, P2RAM)
        E(ldrb_imm, 0, 6, 0)
        E(cmp_imm, 0, 0)
        bc("kn_p2", "ne")
    E(strb_imm, 5, 4, O_LAST)
    E(bl, "c_gmvalid")
    E(cmp_imm, 0, 0)
    E(b_cond, "kn_x", "eq")                                               # nothing linked
    E(mov_reg, 4, 0)                                                      # r4 = the scene records
    E(movs_imm, 7, 0)                                                     # r7 = 8 row + track
    a.label("kn_l")
    E(lsrs_imm, 0, 7, 3)
    E(lsls_imm, 0, 0, 3)
    E(adds_reg, 0, 0, 5)
    E(mov_reg, 1, 4)
    E(bl, "c_gmaddr")
    E(ldrb_imm, 0, 0, 0)
    E(lsls_imm, 1, 7, 29)
    E(lsrs_imm, 1, 1, 29)
    E(lsrs_reg, 0, 1)
    E(lsls_imm, 0, 0, 31)
    E(b_cond, "kn_n", "eq")
    E(mov_reg, 0, 7)
    E(mov_reg, 1, 5)
    E(ldr_sp, 2, 8)                                                       # the delta
    E(bl, "c_gmcall")
    a.label("kn_n")
    E(adds_imm8, 7, 1)
    E(cmp_imm, 7, 32)
    E(b_cond, "kn_l", "lo")
    if P2:
        E(b, "kn_x")
        a.label("kn_p2")                                                  # r6 = P2, r5 = the knob = the track
        E(movs_imm, 7, 0)                                                 # r7 = the row
        a.label("k2_l")
        E(adds_reg, 0, 6, 7)
        E(ldrb_imm, 0, 0, 1)
        E(lsrs_reg, 0, 5)
        E(lsrs_imm, 0, 0, 1)
        E(b_cond, "k2_n", "cc")
        E(cmp_imm, 7, 1)
        E(b_cond, "k2_pan", "eq")
        E(mov_reg, 0, 5)
        E(movs_imm, 1, P2_KNOBS[0])
        E(cmp_imm, 7, 0)
        E(b_cond, "k2_c", "eq")
        E(movs_imm, 1, P2_KNOBS[2])
        E(cmp_imm, 7, 2)
        E(b_cond, "k2_c", "eq")
        E(movs_imm, 1, P2_KNOBS[3])
        E(b, "k2_c")
        a.label("k2_pan")
        E(movs_imm, 0, 8 * 4)                                             # c_gmcall's row 4: the pan
        E(adds_reg, 0, 0, 5)
        a.label("k2_c")
        E(ldr_sp, 2, 8)                                                   # the delta
        E(bl, "c_gmcall")
        a.label("k2_n")
        E(adds_imm8, 7, 1)
        E(cmp_imm, 7, 4)
        E(b_cond, "k2_l", "lo")
    a.label("kn_x")
    E(pop_list, [0, 1, 2, 4, 5, 6, 7], pc=True)                           # swallowed
    a.label("kn_p")
    E(raw, popw([0, 1, 2, 4, 5, 6, 7], lr=True))
    a.label("kn_q")
    E(push_list, [4, 5, 6], lr=True)                                      # the stock's first two
    E(mov_reg, 4, 0)
    E(b_w, KNOB_CONT)

    # ---- c_gmcall(r0 = 8 row + track, r1 = knob, r2 = delta): one target
    a.label("c_gmcall")
    E(push_list, [4, 5, 6, 7], lr=True)
    E(mov_reg, 5, 1)
    E(mov_reg, 6, 2)
    E(lsls_imm, 4, 0, 29)
    E(lsrs_imm, 4, 4, 29)                                                 # r4 = the track
    E(lsrs_imm, 3, 0, 3)                                                  # r3 = the row
    if P2:                                                                # (gmpage2) row 4 = the pan: the level's code on the pans page
        E(cmp_imm, 3, 4)
        E(b_cond, "gc_pan", "eq")
    E(cmp_imm, 3, 1)
    E(b_cond, "gc_lv", "eq")
    E(b_cond, "gc_fx", "hi")
    imm32(0, CONT + KSUB)                                                 # row 1: the track's knob sub-view
    E(lsls_imm, 1, 4, 2)
    E(raw, h(0x5847))                                                     # ldr r7, [r0, r1]
    E(cmp_imm, 7, 0)
    E(b_cond, "gc_x", "eq")
    E(mov_reg, 1, 5)
    E(b, "gc_go")
    a.label("gc_lv")                                                      # row 2: the level, the Mixer's page on the levels for the call
    if P2:                                                                # (r5 = the page: 0 the levels, 1 the pans; the knob not needed here)
        E(movs_imm, 5, 0)
        E(b, "gc_lv2")
        a.label("gc_pan")
        E(movs_imm, 5, 1)
        a.label("gc_lv2")
    imm32(7, MIX_PAGE)
    E(ldr_imm, 0, 7, 0xC)
    E(ldrb_imm, 1, 0, 0)
    E(ldr_imm, 2, 7, 0x10)
    E(ldrb_imm, 3, 2, 0)
    E(push_list, [0, 1, 2, 3])
    if P2:
        E(strb_imm, 5, 0, 0)
        E(strb_imm, 5, 2, 0)
    else:
        E(movs_imm, 3, 0)
        E(strb_imm, 3, 0, 0)
        E(strb_imm, 3, 2, 0)
    imm32(0, LEVEL_OBJ)
    E(mov_reg, 1, 4)
    E(mov_reg, 2, 6)
    E(bl, LEVEL_FN)
    E(pop_list, [0, 1, 2, 3])
    E(strb_imm, 1, 0, 0)
    E(strb_imm, 3, 2, 0)
    E(b, "gc_x")
    a.label("gc_fx")                                                      # rows 3 / 4: a send (reverb + 0x10, delay + 0xC)
    E(lsls_imm, 3, 3, 2)
    E(movs_imm, 0, 0x18)
    E(raw, h(0x1AC0))                                                     # subs r0, r0, r3
    imm32(1, FXV)
    E(raw, h(0x5847))                                                     # ldr r7, [r0, r1]
    E(cmp_imm, 7, 0)
    E(b_cond, "gc_x", "eq")
    E(mov_reg, 1, 4)                                                      # strip t = track t
    a.label("gc_go")                                                      # slot 4 (r7 = the sub-view, r1 = its knob, r6 = the delta)
    E(mov_reg, 0, 7)
    E(mov_reg, 2, 6)
    E(ldr_imm, 3, 0, 0)
    E(ldr_imm, 3, 3, 0x10)
    E(blx_reg, 3)
    a.label("gc_x")
    E(pop_list, [4, 5, 6, 7], pc=True)

    # ---- c_gmpad (the pad press's entry: r0 = ctrl, r1 = pad, r2 = velocity)
    a.label("c_gmpad")
    E(cmp_imm, 1, 32)
    bc("pd_q", "hs")
    E(push_list, [0, 1, 2, 4, 5], lr=True)
    E(bl, "c_gmon")
    E(cmp_imm, 0, 0)
    bc("pd_p", "eq")
    E(mov_reg, 4, 0)
    E(ldr_sp, 5, 4)                                                       # r5 = the pad
    E(movs_imm, 0, 1)
    E(lsls_reg, 0, 5)
    E(ldr_imm, 1, 4, O_PADS)
    E(orrs_reg, 1, 0)
    E(str_imm, 1, 4, O_PADS)
    if P2:                                                                # (gmpage2) page 2: the grid's pad toggled
        imm32(2, P2RAM)
        E(ldrb_imm, 0, 2, 0)
        E(cmp_imm, 0, 0)
        E(b_cond, "pd_1", "eq")
        E(lsrs_imm, 0, 5, 3)
        E(adds_reg, 2, 2, 0)
        E(lsls_imm, 1, 5, 29)
        E(lsrs_imm, 1, 1, 29)
        E(movs_imm, 0, 1)
        E(lsls_reg, 0, 1)
        E(ldrb_imm, 1, 2, 1)
        E(eors_reg, 1, 0)
        E(strb_imm, 1, 2, 1)
        E(pop_list, [0, 1, 2, 4, 5], pc=True)
        a.label("pd_1")
    E(lsrs_imm, 0, 5, 3)
    E(lsls_imm, 0, 0, 3)
    E(ldrb_imm, 1, 4, O_LAST)
    E(adds_reg, 0, 0, 1)                                                  # i = 8 row + the picked knob
    E(lsls_imm, 1, 5, 29)
    E(lsrs_imm, 1, 1, 29)                                                 # the track
    E(bl, "c_gmtog")
    E(pop_list, [0, 1, 2, 4, 5], pc=True)
    a.label("pd_p")
    E(raw, popw([0, 1, 2, 4, 5], lr=True))
    a.label("pd_q")
    E(b_w, prev["pad"])

    # ---- c_gmpadup (the pad release's entry: r0 = ctrl, r1 = pad): a pad pressed in the view released in it
    a.label("c_gmpadup")
    E(cmp_imm, 1, 32)
    bc("pu_q", "hs")
    E(push_list, [0, 1, 4], lr=True)
    E(bl, "c_gmst")
    E(cmp_imm, 0, 0)
    bc("pu_p", "eq")
    E(ldr_sp, 1, 4)
    E(movs_imm, 2, 1)
    E(lsls_reg, 2, 1)
    E(ldr_imm, 3, 0, O_PADS)
    E(tst_reg, 3, 2)
    bc("pu_p", "eq")
    E(bics_reg, 3, 2)
    E(str_imm, 3, 0, O_PADS)
    E(pop_list, [0, 1, 4], pc=True)
    a.label("pu_p")
    E(raw, popw([0, 1, 4], lr=True))
    a.label("pu_q")
    E(b_w, prev["padup"])

    # ---- c_gmled (the LED task's calls: ctrl, frame; ledslim's shape): the chain, then the view over it
    a.label("c_gmled")
    E(push_list, [4, 5, 6, 7], lr=True)
    E(mov_reg, 4, 1)
    E(bl, prev["led"])
    E(bl, "c_gmst")
    E(mov_reg, 5, 0)
    E(cmp_imm, 5, 0)
    bc("ld_x", "eq")
    E(ldrb_imm, 0, 5, O_ON)
    E(cmp_imm, 0, 0)
    bc("ld_x", "eq")
    E(ldrb_imm, 6, 5, O_BITS)                                             # the chord's second still held: long after 500 ms
    E(movs_imm, 0, 0xC)
    E(tst_reg, 6, 0)
    E(b_cond, "ld_k0", "eq")
    E(bl, "c_gmnow")
    E(ldrb_imm, 1, 5, O_T)
    E(raw, h(0x1A40))                                                     # subs r0, r0, r1
    E(lsls_imm, 0, 0, 24)
    E(lsrs_imm, 0, 0, 24)
    E(cmp_imm, 0, HOLD)
    E(b_cond, "ld_k0", "lo")
    E(movs_imm, 0, B_LONG)
    E(orrs_reg, 6, 0)
    E(strb_imm, 6, 5, O_BITS)
    a.label("ld_k0")
    E(bl, L["c_rst"])                                                     # kbright's overlay emptied: our knob codes as they are
    E(adds_imm8, 0, KB.O_KB + KB.K_MASK)
    E(movs_imm, 1, 0)
    E(strb_imm, 1, 0, 0)
    if P2:                                                                # (gmpage2) page 2: the grid, the knobs in their tracks' colours
        imm32(6, P2RAM)
        E(ldrb_imm, 0, 6, 0)
        E(cmp_imm, 0, 0)
        bc("ld_g1", "eq")
        imm32(3, COLS)
        E(movs_imm, 7, 0)
        a.label("ld_gp")
        E(lsrs_imm, 0, 7, 3)
        E(adds_reg, 0, 0, 6)
        E(ldrb_imm, 0, 0, 1)
        E(lsls_imm, 1, 7, 29)
        E(lsrs_imm, 1, 1, 29)
        E(lsrs_reg, 0, 1)
        E(movs_imm, 2, 9)
        E(lsls_imm, 0, 0, 31)
        E(b_cond, "ld_gc", "eq")
        E(movs_imm, 2, 1)
        a.label("ld_gc")
        E(adds_reg, 1, 1, 2)
        E(lsls_imm, 1, 1, 1)
        E(ldrh_reg, 0, 3, 1)
        E(lsls_imm, 1, 7, 1)
        E(strh_reg, 0, 4, 1)
        E(adds_imm8, 7, 1)
        E(cmp_imm, 7, 32)
        E(b_cond, "ld_gp", "lo")
        E(movs_imm, 7, 0)
        a.label("ld_gk")
        E(lsls_imm, 1, 7, 1)
        E(adds_imm8, 1, 2)
        E(ldrh_reg, 0, 3, 1)
        E(adds_imm8, 1, 2 * LED_KNOB0 - 2)
        E(strh_reg, 0, 4, 1)
        E(adds_imm8, 7, 1)
        E(cmp_imm, 7, 8)
        E(b_cond, "ld_gk", "lo")
        E(b, "ld_pm")
        a.label("ld_g1")
    E(bl, "c_gmvalid")
    E(mov_reg, 6, 0)                                                      # r6 = the scene records (0: nothing linked)
    E(movs_imm, 7, 0)                                                     # the 32 pads
    a.label("ld_p")
    E(movs_imm, 2, 9)
    E(cmp_imm, 6, 0)
    E(b_cond, "ld_pc", "eq")
    E(lsrs_imm, 0, 7, 3)
    E(lsls_imm, 0, 0, 3)
    E(ldrb_imm, 1, 5, O_LAST)
    E(adds_reg, 0, 0, 1)
    E(mov_reg, 1, 6)
    E(bl, "c_gmaddr")
    E(ldrb_imm, 0, 0, 0)
    E(lsls_imm, 1, 7, 29)
    E(lsrs_imm, 1, 1, 29)
    E(lsrs_reg, 0, 1)
    E(movs_imm, 2, 9)                                                     # (c_gmaddr took r2; set before the flag test)
    E(lsls_imm, 0, 0, 31)
    E(b_cond, "ld_pc", "eq")
    E(movs_imm, 2, 1)
    a.label("ld_pc")
    E(lsls_imm, 1, 7, 29)
    E(lsrs_imm, 1, 1, 29)
    E(adds_reg, 1, 1, 2)
    E(lsls_imm, 1, 1, 1)
    imm32(3, COLS)
    E(ldrh_reg, 0, 3, 1)
    E(lsls_imm, 1, 7, 1)
    E(strh_reg, 0, 4, 1)
    E(adds_imm8, 7, 1)
    E(cmp_imm, 7, 32)
    E(b_cond, "ld_p", "lo")
    E(movs_imm, 7, 0)                                                     # the 8 knobs
    a.label("ld_k")
    E(movs_imm, 3, 0)                                                     # r3 = its tracks in any row
    E(cmp_imm, 6, 0)
    E(b_cond, "ld_kg", "eq")
    E(push_list, [7])
    a.label("ld_kr")
    E(mov_reg, 0, 7)
    E(mov_reg, 1, 6)
    E(push_list, [3])
    E(bl, "c_gmaddr")
    E(pop_list, [3])
    E(ldrb_imm, 0, 0, 0)
    E(orrs_reg, 3, 0)
    E(adds_imm8, 7, 8)
    E(cmp_imm, 7, 32)
    E(b_cond, "ld_kr", "lo")
    E(pop_list, [7])
    a.label("ld_kg")
    E(ldrb_imm, 2, 5, O_LAST)
    E(movs_imm, 0, 0)
    E(cmp_imm, 3, 0)
    E(b_cond, "ld_kl", "ne")
    E(cmp_reg, 7, 2)
    E(b_cond, "ld_kw", "ne")
    E(movs_imm, 0, DIM_WHITE)                                             # the picked one, unlinked
    E(b, "ld_kw")
    a.label("ld_kl")
    E(movs_imm, 1, 1)                                                     # its first track: bright on the picked knob, dim on the others
    a.label("ld_b")
    E(lsrs_imm, 0, 3, 1)
    E(b_cond, "ld_bf", "cs")
    E(mov_reg, 3, 0)
    E(adds_imm8, 1, 1)
    E(b, "ld_b")
    a.label("ld_bf")
    E(cmp_reg, 7, 2)
    E(b_cond, "ld_bs", "eq")
    E(adds_imm8, 1, 8)
    a.label("ld_bs")
    E(lsls_imm, 1, 1, 1)
    imm32(3, COLS)
    E(ldrh_reg, 0, 3, 1)
    a.label("ld_kw")
    E(lsls_imm, 1, 7, 1)
    E(adds_imm8, 1, 2 * LED_KNOB0)
    E(strh_reg, 0, 4, 1)
    E(adds_imm8, 7, 1)
    E(cmp_imm, 7, 8)
    E(b_cond, "ld_k", "lo")
    if P2:
        a.label("ld_pm")
    E(movs_imm, 0, COL_WHITE)                                             # Patterns, Mixer: white
    E(movs_imm, 1, 2 * LED_PAT)
    E(strh_reg, 0, 4, 1)
    E(movs_imm, 1, 2 * LED_MIX)
    E(strh_reg, 0, 4, 1)
    if P2:                                                                # (gmpage2) the Octave button to the other page white, the other off
        imm32(2, P2RAM)
        E(ldrb_imm, 2, 2, 0)
        E(movs_imm, 3, 0)
        E(movs_imm, 1, 2 * LED_UP)
        E(movs_imm, 5, 2 * LED_DN)
        E(cmp_imm, 2, 0)
        E(b_cond, "ld_o1", "eq")
        E(movs_imm, 1, 2 * LED_DN)
        E(movs_imm, 5, 2 * LED_UP)
        a.label("ld_o1")
        E(strh_reg, 0, 4, 1)
        E(strh_reg, 3, 4, 5)
    a.label("ld_x")
    E(pop_list, [4, 5, 6, 7], pc=True)
    return a.assemble()


def install(img, report, base_addr):
    """Append the code; heads of the button press / release, the pad press / release, the knob entry and the LED task's calls (before ledslim,
    which flattens the LED head)."""
    import rhbuild
    BASE = rhbuild.BASE
    assert "ledslim" not in report, "gmview: its LED head goes in before ledslim"
    assert "polydiag" not in report, "gmview shares its RAM with polydiag (rhstate.SHARED)"
    lab = lambda m, k: int(report[m]["labels"][k], 16)                     # noqa: E731
    L = dict(c_ciok=lab("countin", "c_ciok"), c_cishift=lab("countin", "c_cishift"), c_rst=lab("rhstate", "c_rst"))
    prev = dict(btn=rhbuild.bw_target(img, CI.BTN_ENTRY), rel=rhbuild.bw_target(img, CI.BTN_RELEASE), pad=rhbuild.bw_target(img, PAD_PRESS),
                padup=rhbuild.bw_target(img, PAD_REL), led=rhbuild.bl_target(img, CI.LED_CALLS[0]))
    assert all(rhbuild.bl_target(img, c) == prev["led"] for c in CI.LED_CALLS)
    code, labels = arm_code(base_addr, L, prev)
    img += bytes([0xFF]) * (base_addr - BASE - len(img)) + code
    while len(img) % 4:
        img += bytes([0xFF])
    for at, k, lb in ((CI.BTN_ENTRY, "btn", "c_gmbtn"), (CI.BTN_RELEASE, "rel", "c_gmrel"), (PAD_PRESS, "pad", "c_gmpad"),
                      (PAD_REL, "padup", "c_gmpadup")):
        rhbuild.patch(img, at, f"b.w #{prev[k]:#x}", b_w(at, labels[lb]))
    rhbuild.patch(img, KNOB, KNOB_HEAD, b_w(KNOB, labels["c_gmknob"]))
    for c in CI.LED_CALLS:
        rhbuild.patch(img, c, f"bl #{prev['led']:#x}", bl(c, labels["c_gmled"]))
    report["gmview"] = dict(prev={k: hex(v) for k, v in prev.items()}, labels={k: hex(v) for k, v in labels.items() if k.startswith("c_")})
    return labels, code
