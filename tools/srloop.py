"""Sample Rec -> a track's loop (MIT; RH115; the user, 2026-11-22: «I want to record something and immediately loop the recording inside one
of the tracks.  In Sample Rec View, press duplicate+track to choose your target track.  The selected track flashes yellow.  Press clear once
to cancel your selection.  When you record, the currently selected pattern on the target track is overwritten.  The just recorded sample is
played in step 1 in one-shot mode.  In case fixed length is selected during record, the target pattern length under Pattern Settings is
adjusted to the length of the sample»; docs/PRUEBA_RH115.md).

  * The target: in the Sample Rec view, Duplicate held + a track button = that track (the press swallowed: the stock would leave the view,
    trkcopy would take a copy's source; not the FX sequencer's track, whose flip is a Grid FX slot); Clear pressed there without Shift
    (Shift + Clear = countin's metronome) = no target, and no overwrite of a recording running (the press goes on to the stock: Clear held +
    the chosen slot still deletes it).  The target's button blinks yellow (0x2F / dark, 256 ms) while the Sample Rec view is on the screen.
    In RAM only (zero at each boot).
  * The recording: the Fixed Recording object's state listener (its vtable word 0x08068FDC, 0x0803CDA7; the stock's runs first) sees every
    commit of the sampler's state store 0x200425EC: at state 3 (recording) with a target, it latches the target, the slot n (byte + 0x34
    of the Sample Rec controller 0x200484F0), the pattern edited on the target track (p0 of [its pattern object + 0x28]) and Fixed
    Recording's code (p0 of 0x20048538: 0xFF off, 0..3 = 8 << code sixteenths); the next other state (the user's stop, Fixed Recording's
    timer, core 1 stopping by itself, a forced stop) marks it done.  A take started before the LED task took the one before (a slot
    changed while recording: the stock stops it and arms the new slot) is latched in its place.  Duplicate + another track while recording
    moves the overwrite to that track (its edited pattern then).
  * The overwrite, in the LED task (the UI task, after the chain: no lock or note held), once no project save / load is in flight (p1 of
    the session's [0x20042FF4 + 0x48] = 0) and stereorec is not normalizing / splitting the take (its phase 6 / 7): the pattern's settings
    kept, the stock's clear of a pattern through its chain (0x08036402: xlanes' extra lanes, modmx's byte 7, then 0x08047AD8), step 1
    written in the pattern (note 0x48, gate 6, micro step 1, velocity 127, probability 7, the sample flip = n; drumpat's byte of the step 0),
    the settings (first step 1; with Fixed Recording: L = n16 sixteenths at the pattern's sync rate, or at 1/16 ((n16 + 1) / 2 steps at
    1/8 past 32) when it is not a whole number of steps or would pass 32; n16 = 8 << code, or round(length x n16 / target) for a take
    stopped early (0x0804A4E4(n) below Fixed Recording's target [0x20048580 + 4 n]); the direction forward, porder's order 0), then the
    stock's Duplicate of a pattern 0x080479AC(object, the pattern itself, p) to bring the edit stores (ST1 / ST2 / ST3) and the views in
    step; then the track's play mode = one-shot (the parameter router 0x20043740: id 0x10 t + 9, value 0, as Sample mode's pad 25).  A
    target that became the FX sequencer's track meanwhile: nothing.
RAM: 8 B at fxseq.FXR + 512 (rhstate's second block, zeroed at each boot; modmx's room past its last use): + 0 the target + 1, + 1 the latch
(1 recording, 2 done), + 2 n, + 3 the pattern, + 4 Fixed Recording's code, + 5 the track latched.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from thumb import (Asm, add_sp_imm, adds_imm8, adds_reg, ands_reg, b, b_cond, b_w, bics_reg, bl, blx_reg, cmp_imm, cmp_reg, h, ldr_imm,  # noqa: E402
                   ldr_sp, ldrb_imm, ldrb_w, lsls_imm, lsls_reg, lsrs_imm, mov_reg, movs_imm, movt, movw, muls, pop_list, push_list, raw, str_imm,
                   str_sp, strb_imm, strb_reg, strh_imm, sub_sp_imm, subs_imm8)
import countin as CI  # noqa: E402
import fxseq as FX  # noqa: E402
import modmx as MX  # noqa: E402
import rhstate  # noqa: E402

CTRL, O_VIEW, O_HELD = CI.CTRL, 0x7C, 0xA0
SR_VIEW, SR_VT = 0x2004DC90, 0x08067A08              # the Sample Rec view (button 18)
ID_CLEAR, BIT_DUP = 23, 24
SRC, O_N = 0x200484F0, 0x34                          # the Sample Rec controller: + 0x34 the slot armed / recorded
ST_STORE, REC = 0x200425EC, 3                        # the sampler's state store: p0 3 = recording
FIX_STORE, FIX_OFF = 0x20048538, 0xFF                # Fixed Recording: p0 0xFF off, 0..3 = 8 << code sixteenths
FIX_VT, FIX_LIS = 0x08068FDC, 0x0803CDA6             # the Fixed Recording object's vtable word 0: its state listener
POBJ, PSTRIDE, O_BASE, O_EDIT, PAT_SZ = 0x2003D508, 0x66C, 4, 0x28, 0xA28
O_SET, O_ORDER, O_DQ = 0x100, 0x107, 0x108           # last | first << 8 | rate << 16 | direction << 24; porder's order; drumpat's step bytes
CLEAR_CALL, DUP = MX.PCLR_CALL, MX.DUP               # the clear of a pattern through its chain; the stock's Duplicate of a pattern
ROUTER, ID_MODE, ONESHOT = 0x20043740, 9, 0          # vtable[0](router, 0x10 t + 9, 0) = one-shot (Sample mode's pad 25)
STEP1 = (0x48, 6, 1, 127)                            # note (native), gate (one step), micro step 1, velocity
PROB = 7
LED_TRK0, COL, BLINK_BIT = 32, 0x2F, 8               # the track buttons' LEDs; yellow (the mod's Duplicate-armed colour); 256 ms
RATE_16, RATE_8 = 3, 5                               # 1/16, 1/8
FIX_TGT, SLEN = 0x20048580, 0x0804A4E4               # Fixed Recording's target samples (+ 4 n); a slot's length 0x0804A4E4(n)
MGR, O_SESS = 0x20042FF4, 0x48                       # the session: [+ 0x48] p1 = 2 a save in flight (1: another operation)
PH_NORM = 6                                          # stereorec's phases 6 / 7: the stereo take normalized / split
RAM, LEN = FX.FXR + 512, 8
S_TGT, S_ST, S_N, S_P, S_FX, S_T = 0, 1, 2, 3, 4, 5
LATCH, PEND = 1, 2
assert RAM + LEN <= rhstate.ST2 + rhstate.OFF2["modmx"][0] + rhstate.OFF2["modmx"][1]
assert RAM - (rhstate.ST2 + rhstate.OFF2["modmx"][0]) >= MX.R_OFF + 8 * 2 * 32, "srloop: its RAM over modmx's"


def ticks(rate):
    """the sequencer's ticks per step (24 a quarter note) at sync rate 0..7: 2, 3, 4, 6, 8, 12, 16, 24"""
    return (2 + (rate & 1)) << (rate >> 1)


def model_settings(old, code, length=None, target=None):
    """the pattern's settings word (+ 0x100: last | first << 8 | rate << 16 | direction << 24) after the overwrite; code = Fixed Recording's
    (0xFF off); length / target = the slot's length and Fixed Recording's target in samples (a take stopped early: fewer sixteenths)
    -> (word, porder's order cleared)"""
    if code > 3:
        return old & ~0xFF00, False
    n16 = 8 << code
    if target and length is not None and length < target:
        n16 = max(1, (2 * length * n16 + target) // (2 * target))
    rate = (old >> 16) & 7
    q = 6 * n16
    if q % ticks(rate) == 0 and q // ticks(rate) <= 32:
        steps = q // ticks(rate)
    elif n16 <= 32:
        rate, steps = RATE_16, n16
    else:
        rate, steps = RATE_8, (n16 + 1) // 2
    return (steps - 1) | rate << 16, True


def popw(regs, lr=False): return h(0xE8BD) + h(sum(1 << r for r in regs) | (1 << 14 if lr else 0))


def arm_code(base, L, prev):
    a = Asm(base)
    E = a.emit

    def imm32(rd, v):
        E(movw, rd, v & 0xFFFF)
        E(movt, rd, (v >> 16) & 0xFFFF)

    # ---- c_slram() -> r0 = our 8 bytes (0 before the stock is up or without our RAM); clobbers r1-r3
    a.label("c_slram")
    E(push_list, [3], lr=True)
    E(bl, L["c_ciok"])
    E(cmp_imm, 0, 0)
    E(b_cond, "sr_x", "eq")
    E(bl, L["c_rram"])
    E(cmp_imm, 0, 0)
    E(b_cond, "sr_x", "eq")
    imm32(0, RAM)
    a.label("sr_x")
    E(pop_list, [3], pc=True)

    # ---- c_slon() -> r0 = 1 with the Sample Rec view on the screen (call after c_slram); clobbers r1
    a.label("c_slon")
    imm32(0, CTRL)
    E(ldr_imm, 0, 0, O_VIEW)
    imm32(1, SR_VIEW)
    E(cmp_reg, 0, 1)
    E(b_cond, "so_0", "ne")
    E(ldr_imm, 0, 0, 0)
    imm32(1, SR_VT)
    E(cmp_reg, 0, 1)
    E(b_cond, "so_0", "ne")
    E(movs_imm, 0, 1)
    E(raw, h(0x4770))
    a.label("so_0")
    E(movs_imm, 0, 0)
    E(raw, h(0x4770))

    def bc(target, cond):                                                 # a conditional branch of any reach
        inv = {"eq": "ne", "ne": "eq", "lo": "hs", "hs": "lo", "hi": "ls", "ls": "hi"}[cond]
        bc.n += 1
        n = f"_b{bc.n}"
        E(b_cond, n, inv)
        E(b, target)
        a.label(n)
    bc.n = 0

    # ---- c_slbtn (the button press's entry: r0 = ctrl, r1 = id): in Sample Rec, Duplicate + track = the target; Clear = none
    a.label("c_slbtn")
    E(cmp_imm, 1, 8)
    E(b_cond, "sb_go", "lo")
    E(cmp_imm, 1, ID_CLEAR)
    E(b_cond, "sb_go", "eq")
    E(b_w, prev["btn"])
    a.label("sb_go")
    E(push_list, [0, 1, 4, 5, 6], lr=True)
    E(bl, "c_slram")
    E(mov_reg, 4, 0)
    E(cmp_imm, 4, 0)
    E(b_cond, "sb_p", "eq")
    E(bl, "c_slon")
    E(cmp_imm, 0, 0)
    E(b_cond, "sb_p", "eq")
    E(raw, h(0x9D01))                                                     # ldr r5, [sp, #4]: the id
    E(cmp_imm, 5, ID_CLEAR)
    E(b_cond, "sb_c", "eq")
    imm32(0, CTRL)
    E(raw, h(0xF8D0) + h(0x00A0))                                         # ldr.w r0, [r0, #0xa0]: the buttons held
    E(lsls_imm, 0, 0, 31 - BIT_DUP)
    E(b_cond, "sb_p", "pl")                                               # Duplicate not held: the stock's
    if L.get("c_fxis"):                                                   # the FX sequencer's track: no target (its flip is a Grid FX slot)
        E(mov_reg, 0, 5)
        E(bl, L["c_fxis"])
        E(cmp_imm, 0, 0)
        E(b_cond, "sb_s", "ne")
    E(adds_imm8, 5, 1)
    E(strb_imm, 5, 4, S_TGT)                                              # the target = track + 1
    E(subs_imm8, 5, 1)
    E(ldrb_imm, 0, 4, S_ST)
    E(cmp_imm, 0, LATCH)
    E(b_cond, "sb_s", "ne")
    E(bl, "c_sltp")                                                       # a recording running: its overwrite moves to this track
    a.label("sb_s")
    E(pop_list, [0, 1, 4, 5, 6], pc=True)                                 # swallowed
    a.label("sb_c")                                                       # Clear: no target (not with Shift: the metronome)
    E(bl, L["c_cishift"])
    E(cmp_imm, 0, 0)
    E(b_cond, "sb_p", "ne")
    E(movs_imm, 0, 0)
    E(strh_imm, 0, 4, S_TGT)                                              # the target and any latch
    a.label("sb_p")
    E(raw, popw([0, 1, 4, 5, 6], lr=True))
    E(b_w, prev["btn"])

    # ---- c_sltp(r4 = our RAM, r5 = track): the track latched and the pattern edited on it; clobbers r0-r3
    a.label("c_sltp")
    E(push_list, [3], lr=True)
    E(strb_imm, 5, 4, S_T)
    E(movw, 0, PSTRIDE)
    E(muls, 0, 5)
    imm32(1, POBJ)
    E(adds_reg, 0, 0, 1)
    E(ldr_imm, 0, 0, O_EDIT)
    E(movs_imm, 1, 0)
    E(bl, CI.PARAM_NEW)
    E(ldrb_imm, 0, 0, 0)
    E(strb_imm, 0, 4, S_P)
    E(pop_list, [3], pc=True)

    # ---- c_slfix (the Fixed Recording object's state listener, as the stock's: its arguments): the stock's, then the latch
    a.label("c_slfix")
    E(push_list, [4, 5, 6], lr=True)
    E(bl, FIX_LIS)
    E(bl, "c_slram")
    E(mov_reg, 4, 0)
    E(cmp_imm, 4, 0)
    E(b_cond, "fx_x", "eq")
    imm32(0, ST_STORE)
    E(movs_imm, 1, 0)
    E(bl, CI.PARAM_GET)
    E(ldrb_imm, 0, 0, 0)
    E(ldrb_imm, 1, 4, S_ST)
    E(cmp_imm, 0, REC)
    E(b_cond, "fx_e", "ne")
    E(cmp_imm, 1, LATCH)
    E(b_cond, "fx_x", "eq")                                               # latched already (one done and not yet taken: this one wins)
    E(ldrb_imm, 5, 4, S_TGT)
    E(cmp_imm, 5, 0)
    E(b_cond, "fx_x", "eq")                                               # no target
    E(subs_imm8, 5, 1)
    E(bl, "c_sltp")
    imm32(0, SRC)
    E(ldrb_w, 0, 0, O_N)
    E(strb_imm, 0, 4, S_N)                                                # the slot recording
    imm32(0, FIX_STORE)
    E(movs_imm, 1, 0)
    E(bl, CI.PARAM_GET)
    E(ldrb_imm, 0, 0, 0)
    E(strb_imm, 0, 4, S_FX)                                               # Fixed Recording's code
    E(movs_imm, 0, LATCH)
    E(strb_imm, 0, 4, S_ST)
    E(b, "fx_x")
    a.label("fx_e")                                                       # another state: a recording latched is done
    E(cmp_imm, 1, LATCH)
    E(b_cond, "fx_x", "ne")
    E(movs_imm, 0, PEND)
    E(strb_imm, 0, 4, S_ST)
    a.label("fx_x")
    E(pop_list, [4, 5, 6], pc=True)

    # ---- c_slpat(r4 = the pattern object, r7 = p) -> r0 = the pattern; clobbers r1
    a.label("c_slpat")
    E(ldr_imm, 0, 4, O_BASE)
    E(movw, 1, PAT_SZ)
    E(muls, 1, 7)
    E(adds_reg, 0, 0, 1)
    E(raw, h(0x4770))

    # ---- c_sldo(r5 = our RAM, latch done): the overwrite (not yet with a project's save / load in flight or stereorec's normalize / split)
    a.label("c_sldo")
    E(push_list, [4, 6, 7], lr=True)                                      # (r5 read only)
    E(sub_sp_imm, 8)                                                      # [sp] the settings before, [sp + 4] the sixteenths
    imm32(0, MGR)
    E(ldr_imm, 0, 0, O_SESS)
    E(movs_imm, 1, 1)
    E(bl, CI.PARAM_NEW)
    E(ldrb_imm, 0, 0, 0)
    E(cmp_imm, 0, 0)
    bc("do_x", "ne")                                                      # a save / load in flight: later
    if L.get("st_phase"):
        E(bl, L["c_rst"])
        E(cmp_imm, 0, 0)
        E(b_cond, "do_t", "eq")
        E(ldrb_w, 0, 0, L["st_phase"])
        E(cmp_imm, 0, PH_NORM)
        bc("do_x", "hs")                                                  # a stereo take normalized / split: later
        a.label("do_t")
    E(movs_imm, 0, 0)
    E(strb_imm, 0, 5, S_ST)                                               # taken
    E(ldrb_imm, 6, 5, S_T)
    E(ldrb_imm, 7, 5, S_P)
    E(cmp_imm, 6, 8)
    bc("do_x", "hs")
    E(cmp_imm, 7, 8)
    bc("do_x", "hs")
    if L.get("c_fxis"):
        E(mov_reg, 0, 6)
        E(bl, L["c_fxis"])
        E(cmp_imm, 0, 0)
        bc("do_x", "ne")                                                  # an FX track meanwhile: nothing
    E(movw, 4, PSTRIDE)
    E(muls, 4, 6)
    imm32(0, POBJ)
    E(adds_reg, 4, 4, 0)                                                  # r4 = its pattern object
    E(bl, "c_slpat")
    E(movw, 1, O_SET)
    E(raw, h(0x5840))                                                     # ldr r0, [r0, r1]: the settings kept
    E(str_sp, 0, 0)
    E(mov_reg, 0, 4)
    E(mov_reg, 1, 7)
    E(bl, prev["clear"])                                                  # the stock's clear of the pattern, through its chain
    E(bl, "c_slpat")
    imm32(1, STEP1[0] | STEP1[1] << 8 | STEP1[2] << 16 | STEP1[3] << 24)
    E(str_imm, 1, 0, 0)
    E(ldrb_imm, 1, 5, S_N)
    E(lsls_imm, 1, 1, 8)
    E(adds_imm8, 1, PROB)
    E(strh_imm, 1, 0, 4)                                                  # probability, the sample flip
    E(movs_imm, 1, 0)
    E(strb_imm, 1, 0, 6)
    E(movw, 2, O_DQ)
    E(strb_reg, 1, 0, 2)                                                  # drumpat's byte of step 1
    E(ldrb_imm, 1, 5, S_FX)
    E(cmp_imm, 1, 3)
    E(b_cond, "do_f", "ls")
    E(ldr_sp, 3, 0)
    E(movw, 2, 0xFF00)
    E(bics_reg, 3, 2)                                                     # no Fixed Recording: first step 1, the rest kept
    E(b, "do_s")
    a.label("do_f")                                                       # Fixed Recording: n16 = 8 << code sixteenths, or fewer if it stopped early
    E(ldrb_imm, 0, 5, S_N)
    E(bl, SLEN)                                                           # r0 = the slot's length (final once the stop returned)
    E(ldrb_imm, 1, 5, S_N)
    E(lsls_imm, 1, 1, 2)
    imm32(2, FIX_TGT)
    E(raw, h(0x5851))                                                     # ldr r1, [r2, r1]: Fixed Recording's target (samples)
    E(ldrb_imm, 2, 5, S_FX)
    E(movs_imm, 3, 8)
    E(lsls_reg, 3, 2)                                                     # r3 = 8 << code
    E(cmp_imm, 1, 0)
    E(b_cond, "do_n", "eq")
    E(cmp_reg, 0, 1)
    E(b_cond, "do_n", "hs")                                               # the whole length (the stop timer's 50 ms more)
    E(muls, 0, 3)
    E(lsls_imm, 0, 0, 1)
    E(adds_reg, 0, 0, 1)
    E(lsls_imm, 1, 1, 1)
    E(raw, h(0xFBB0) + h(0xF3F1))                                         # udiv r3, r0, r1: round(length x n16 / target)
    E(cmp_imm, 3, 0)
    E(b_cond, "do_n", "ne")
    E(movs_imm, 3, 1)
    a.label("do_n")                                                       # r3 = the sixteenths
    E(str_sp, 3, 4)
    E(ldr_sp, 0, 0)
    E(lsls_imm, 0, 0, 13)
    E(lsrs_imm, 0, 0, 29)                                                 # r0 = the rate
    E(movs_imm, 1, 1)
    E(ands_reg, 1, 0)
    E(adds_imm8, 1, 2)
    E(lsrs_imm, 2, 0, 1)
    E(lsls_reg, 1, 2)                                                     # r1 = ticks = (2 + (rate & 1)) << (rate >> 1)
    E(movs_imm, 2, 6)
    E(muls, 2, 3)                                                         # 6 x n16 ticks
    E(mov_reg, 3, 2)
    E(raw, h(0xFBB2) + h(0xF2F1))                                         # udiv r2, r2, r1: the steps at the pattern's rate
    E(muls, 1, 2)
    E(cmp_reg, 1, 3)
    E(b_cond, "do_r", "ne")                                               # not a whole number of steps
    E(cmp_imm, 2, 32)
    E(b_cond, "do_l", "ls")
    a.label("do_r")
    E(ldr_sp, 2, 4)
    E(movs_imm, 0, RATE_16)
    E(cmp_imm, 2, 32)
    E(b_cond, "do_l", "ls")
    E(movs_imm, 0, RATE_8)
    E(adds_imm8, 2, 1)
    E(lsrs_imm, 2, 2, 1)                                                  # (n16 + 1) / 2 at 1/8
    a.label("do_l")                                                       # r0 = the rate, r2 = the steps
    E(lsls_imm, 3, 0, 16)
    E(subs_imm8, 2, 1)
    E(adds_reg, 3, 3, 2)                                                  # the last step, first step 1, forward
    E(bl, "c_slpat")
    E(movs_imm, 1, 0)
    E(movw, 2, O_ORDER)
    E(strb_reg, 1, 0, 2)                                                  # porder's order
    a.label("do_s")
    E(bl, "c_slpat")
    E(movw, 1, O_SET)
    E(raw, h(0x5043))                                                     # str r3, [r0, r1]
    E(mov_reg, 1, 0)
    E(mov_reg, 0, 4)
    E(mov_reg, 2, 7)
    E(bl, DUP)                                                            # the pattern onto itself: the stores and the views follow
    imm32(0, ROUTER)
    E(ldr_imm, 3, 0, 0)
    E(ldr_imm, 3, 3, 0)
    E(lsls_imm, 1, 6, 4)
    E(adds_imm8, 1, ID_MODE)
    E(movs_imm, 2, ONESHOT)
    E(blx_reg, 3)                                                         # the track's play mode: one-shot
    a.label("do_x")
    E(add_sp_imm, 8)
    E(pop_list, [4, 6, 7], pc=True)

    # ---- c_slled (the LED task's calls: ctrl, frame): the chain, then a recording done and the target's yellow blink
    a.label("c_slled")
    E(push_list, [4, 5, 6], lr=True)
    E(mov_reg, 4, 1)
    E(bl, prev["led"])
    E(bl, "c_slram")
    E(mov_reg, 5, 0)
    E(cmp_imm, 5, 0)
    E(b_cond, "sl_x", "eq")
    E(ldrb_imm, 0, 5, S_ST)
    E(cmp_imm, 0, PEND)
    E(b_cond, "sl_b", "ne")
    E(bl, "c_sldo")
    a.label("sl_b")
    E(ldrb_imm, 6, 5, S_TGT)
    E(cmp_imm, 6, 0)
    E(b_cond, "sl_x", "eq")
    E(bl, "c_slon")
    E(cmp_imm, 0, 0)
    E(b_cond, "sl_x", "eq")
    imm32(0, CI.HAL_TICK)
    E(ldr_imm, 0, 0, 0)
    E(movs_imm, 1, COL)
    E(lsls_imm, 0, 0, 31 - BLINK_BIT)
    E(b_cond, "sl_w", "pl")
    E(movs_imm, 1, 0)
    a.label("sl_w")
    E(adds_imm8, 6, LED_TRK0 - 1)
    E(lsls_imm, 6, 6, 1)
    E(raw, h(0x53A1))                                                     # strh r1, [r4, r6]
    a.label("sl_x")
    E(pop_list, [4, 5, 6], pc=True)
    return a.assemble()


def install(img, report, base_addr):
    """Append the code; heads of the button press's entry and of the LED task's calls (before ledslim, which flattens the LED head); the
    Fixed Recording object's vtable word 0 -> c_slfix."""
    import rhbuild
    BASE = rhbuild.BASE
    assert "ledslim" not in report, "srloop: its LED head goes in before ledslim"
    assert not ({"icprobe", "stallprof"} & set(report)), "srloop: its RAM is the diagnostic builds'"
    lab = lambda m, k: int(report[m]["labels"][k], 16)                     # noqa: E731
    L = dict(c_ciok=lab("countin", "c_ciok"), c_cishift=lab("countin", "c_cishift"), c_rram=lab("rhstate", "c_rram"),
             c_rst=lab("rhstate", "c_rst"))
    if "fxseq" in report:
        L["c_fxis"] = lab("fxseq", "c_fxis")
    if "stereorec" in report:
        import stereorec as SR
        assert SR.PH_NORM == PH_NORM and SR.PH_SPLIT == PH_NORM + 1 and SR.S_PH == 0
        L["st_phase"] = rhstate.OFF["stereorec"][0]
    prev = dict(btn=rhbuild.bw_target(img, CI.BTN_ENTRY), led=rhbuild.bl_target(img, CI.LED_CALLS[0]),
                clear=rhbuild.bl_target(img, CLEAR_CALL))
    assert all(rhbuild.bl_target(img, c) == prev["led"] for c in CI.LED_CALLS)
    code, labels = arm_code(base_addr, L, prev)
    img += bytes([0xFF]) * (base_addr - BASE - len(img)) + code
    while len(img) % 4:
        img += bytes([0xFF])
    rhbuild.patch(img, CI.BTN_ENTRY, f"b.w #{prev['btn']:#x}", b_w(CI.BTN_ENTRY, labels["c_slbtn"]))
    for c in CI.LED_CALLS:
        rhbuild.patch(img, c, f"bl #{prev['led']:#x}", bl(c, labels["c_slled"]))
    rhbuild.patch_word(img, FIX_VT, FIX_LIS | 1, labels["c_slfix"] | 1)
    report["srloop"] = dict(prev={k: hex(v) for k, v in prev.items()}, prev_led=hex(prev["led"]), ram=hex(RAM),
                            labels={k: hex(v) for k, v in labels.items() if k.startswith("c_")})
    return labels, code
