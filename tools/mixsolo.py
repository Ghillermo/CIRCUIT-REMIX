"""Solo and solo flip on pad 16 of the Mixer (MIT; RH116; CIRCUIT-HACKS' mixsolo v2 of SC50.9 / Beta 5.12 for the Circuit Rhythm 5706, written
again on its code; docs/PRUEBA_RH116.md).

The stock of the Rhythm (read in its image, run on the RAM dump):
  * the Mixer view 0x2004E090 (vtable 0x08067918), its slot 0 = 0x08050C38(view, pad, velocity): pads 0-7 toggle the track's mute in any mode
    (the store [[view + 0x1D8] + [view + 0x1D0] x pad], p0, then the commit 0x0803FBEC: the session writes the record's byte R + 0x28CE4 + t,
    the player [player + 0x28] is the same store); pad 8 in mode 2 = Mute Recall (p0 of [view + 0x1E8]); pads 9-15 in mode 2 nothing; pads
    16-31 the scenes' sub-object; the mode = p0 of [view + 0x1CC] (2 the mixer, 7 Grid FX: pads 14 / 15 its own);
  * the controller's pad press 0x0803D7FE sets bit p of [ctrl + 0x9C] (0x08051B7A) before the view's slot 0; its release clears it and calls
    the view's slot 1 (the Mixer's 0x08050D0E: nothing for pads 0-15);
  * Mute Recall: the applier 0x20043658 (vtable 0x08069658, its listener 0x0803889C) calls 0x08038904 (only from 0x08038900), which writes
    every track's mute from the scene's word (store [0x20042FF4 + 0x30] = 0x2003D034, p(scene)) on a scene change, at Play from the start and
    when Mute Recall is switched on while stopped;
  * a scene saved (Shift + scene pad) takes the mutes into its word (0x080364DE-0x0803651A) and commits it at 0x0803651E.

Ours (Hacks' v2):
  * pad 16 held + pads 1-8 = those tracks sound, every other muted through the stock's toggle; the mutes before saved at the first; again with
    other pads = those (the first saved state stays); pad 16 tapped alone (no track pad while held) = the mutes before come back;
  * pad 16 tapped with no solo = flip: track pads held = only those sound, until let go (the mixer as it was); pad 16 tapped again = off;
    pad 16 held + track pads in flip = a solo;
  * only in mode 2, without Shift (Shift + pads: patchain's repeats, qmute's queued mutes);
  * a project load ends either mode without restoring ("apply the record"'s end); a Mute Recall recall ends a solo / a flip's held pads (the
    scene's mutes stand); a scene saved while the mutes are forced takes the mutes from before; a project saved then: the record's mute bytes
    = the mutes from before;
  * pad 16 (frame index 15), only in the Mixer's mode 2 without Shift: dim peach off, peach held or in a solo, lime in flip (steady codes no
    other function uses).
RAM: 8 B at fxseq.FXR + 520 (rhstate's second block, zeroed at each boot): + 0 mode (0 off, 1 solo, 2 flip), + 1 the mutes before (bit =
track), + 2 pad 16 (bit 0 down, bit 1 used with a track pad), + 3 the flip pads held, + 4 the solo's choice in this press.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from thumb import (Asm, add_sp_imm, adds_imm8, ands_reg, b, b_cond, b_w, bl, cmp_imm, cmp_reg, eors_reg, h, ldr_imm, ldr_sp, ldrb_imm,  # noqa: E402
                   lsls_imm, lsls_reg, lsrs_imm, lsrs_reg, mov_reg, movs_imm, movt, movw, orrs_reg, pop_list, push_list, raw, str_imm, strb_imm,
                   strh_imm)
import countin as CI  # noqa: E402
import fxseq as FX  # noqa: E402
import patchain as PC  # noqa: E402
import qmute as QM  # noqa: E402
import rhstate  # noqa: E402

CTRL, O_VIEW, O_PADS = CI.CTRL, 0x7C, 0x9C               # [ctrl + 0x9C]: the pads held (bit = pad)
MIX_VIEW, MIX_VT = QM.MIX_VIEW, QM.MIX_VT
O_MODE, O_STRIDE, O_STORES = 0x1CC, 0x1D0, 0x1D8
MIX_PAD = 0x08050C38                                     # the stock's slot 0: pads 0-7 toggle the track's mute (any mode)
MODE_MIX = 2
PAD_SOLO = 15
PARAM_GET, WPTR, COMMIT = CI.PARAM_GET, CI.WPTR, CI.COMMIT
LOAD_TAIL = PC.LOAD_TAIL                                 # 0x080379AE: b.w at the end of «apply the record»
RECALL, RECALL_HEAD, RECALL_CONT = 0x08038904, "push {r4, r5, r6, lr}|mov r4, r0", 0x08038908
SCN_COMMIT = 0x0803651E                                  # bl 0x0803FBEC: the scene's mute word committed (r4 = the scene)
SAVE_CALL = 0x08037FD6                                   # bl 0x080472E2: the project save (its chain)
REC, REC_MUTES = 0x2003C0CC, 0x28CE4                     # the record R; its mute bytes R + 0x28CE4 + t
RAM = FX.FXR + 520
S_MODE, S_SAVED, S_P16, S_FLIP, S_CHOICE = 0, 1, 2, 3, 4
SOLO, FLIP = 1, 2
COL_OFF, COL_ON, COL_FLIP = 0x90, 0x76, 0xBD            # peach dim / bright, lime (steady, used by nothing else)
assert RAM + 8 <= rhstate.ST2 + rhstate.OFF2["modmx"][0] + rhstate.OFF2["modmx"][1]
assert RAM >= __import__("srloop").RAM + __import__("srloop").LEN, "mixsolo: its RAM over srloop's"


def popw(regs, lr=False): return h(0xE8BD) + h(sum(1 << r for r in regs) | (1 << 14 if lr else 0))
def ldr_w(rt, rn, imm12): return h(0xF8D0 | rn) + h(rt << 12 | imm12)


def arm_code(base, L, prev, opts):
    a = Asm(base)
    E = a.emit

    def imm32(rd, v):
        E(movw, rd, v & 0xFFFF)
        E(movt, rd, (v >> 16) & 0xFFFF)

    # ---- c_msram() -> r0 = our 8 B (0 before the stock is up or without our RAM); clobbers r1-r3
    a.label("c_msram")
    E(push_list, [3], lr=True)
    E(bl, L["c_ciok"])
    E(cmp_imm, 0, 0)
    E(b_cond, "mr_x", "eq")
    E(bl, L["c_rram"])
    E(cmp_imm, 0, 0)
    E(b_cond, "mr_x", "eq")
    imm32(0, RAM)
    a.label("mr_x")
    E(pop_list, [3], pc=True)

    # ---- c_msmute(r0 = track) -> r0 = 1 muted / 0; clobbers r1-r3
    a.label("c_msmute")
    E(push_list, [4], lr=True)
    E(mov_reg, 1, 0)
    imm32(4, MIX_VIEW)
    E(raw, ldr_w(0, 4, O_STRIDE))
    E(raw, h(0x4348))                                                     # muls r0, r1
    E(raw, ldr_w(1, 4, O_STORES))
    E(raw, h(0x5808))                                                     # ldr r0, [r1, r0]
    E(movs_imm, 1, 0)
    E(bl, PARAM_GET)
    E(ldrb_imm, 0, 0, 0)
    E(cmp_imm, 0, 0)
    E(b_cond, "mm_x", "eq")
    E(movs_imm, 0, 1)
    a.label("mm_x")
    E(pop_list, [4], pc=True)

    # ---- c_msget() -> r0 = the mutes (bit = track); clobbers r1-r3
    a.label("c_msget")
    E(push_list, [4, 5, 6], lr=True)
    E(movs_imm, 5, 0)
    E(movs_imm, 6, 0)
    a.label("mg_l")
    E(mov_reg, 0, 5)
    E(bl, "c_msmute")
    E(lsls_reg, 0, 5)
    E(orrs_reg, 6, 0)
    E(adds_imm8, 5, 1)
    E(cmp_imm, 5, 8)
    E(b_cond, "mg_l", "lo")
    E(mov_reg, 0, 6)
    E(pop_list, [4, 5, 6], pc=True)

    # ---- c_msset(r0 = the mutes wanted): each track that differs through the stock's toggle; clobbers r0-r3
    a.label("c_msset")
    E(push_list, [4, 5, 6], lr=True)
    E(mov_reg, 6, 0)
    E(movs_imm, 5, 0)
    a.label("ms_l")
    E(mov_reg, 0, 5)
    E(bl, "c_msmute")
    E(mov_reg, 1, 6)
    E(lsrs_reg, 1, 5)
    E(movs_imm, 2, 1)
    E(ands_reg, 1, 2)
    E(cmp_reg, 0, 1)
    E(b_cond, "ms_n", "eq")
    imm32(0, MIX_VIEW)
    E(mov_reg, 1, 5)
    E(movs_imm, 2, 127)
    E(bl, MIX_PAD)
    a.label("ms_n")
    E(adds_imm8, 5, 1)
    E(cmp_imm, 5, 8)
    E(b_cond, "ms_l", "lo")
    E(pop_list, [4, 5, 6], pc=True)

    # ---- c_msmix() -> r0 = 1 with the Mixer on the screen in its mode 2; clobbers r1-r3
    a.label("c_msmix")
    E(push_list, [3], lr=True)
    imm32(0, CTRL)
    E(ldr_imm, 0, 0, O_VIEW)
    imm32(1, MIX_VIEW)
    E(cmp_reg, 0, 1)
    E(b_cond, "mx0", "ne")
    E(raw, ldr_w(0, 1, O_MODE))
    E(movs_imm, 1, 0)
    E(bl, PARAM_GET)
    E(ldrb_imm, 0, 0, 0)
    E(cmp_imm, 0, MODE_MIX)
    E(b_cond, "mx0", "ne")
    E(movs_imm, 0, 1)
    E(pop_list, [3], pc=True)
    a.label("mx0")
    E(movs_imm, 0, 0)
    E(pop_list, [3], pc=True)

    # ---- c_msforce(r0 = our RAM) -> r0 = 1 while the mutes are ours (a solo, or a flip with pads held); clobbers r1
    a.label("c_msforce")
    E(ldrb_imm, 1, 0, S_MODE)
    E(cmp_imm, 1, SOLO)
    E(b_cond, "mf_1", "eq")
    E(cmp_imm, 1, FLIP)
    E(b_cond, "mf_0", "ne")
    E(ldrb_imm, 1, 0, S_FLIP)
    E(cmp_imm, 1, 0)
    E(b_cond, "mf_1", "ne")
    a.label("mf_0")
    E(movs_imm, 0, 0)
    E(raw, h(0x4770))
    a.label("mf_1")
    E(movs_imm, 0, 1)
    E(raw, h(0x4770))

    # ---- c_mspad (the Mixer view's slot 0: view, pad, velocity): pad 16, and pads 1-8 while pad 16 is held or in flip
    a.label("c_mspad")
    E(cmp_imm, 1, PAD_SOLO)
    E(b_cond, "mp_go", "eq")
    E(cmp_imm, 1, 8)
    E(b_cond, "mp_f", "hs")
    a.label("mp_go")
    E(push_list, [0, 1, 2, 4, 5, 6, 7], lr=True)
    E(mov_reg, 4, 0)
    E(mov_reg, 5, 1)
    E(bl, "c_msram")
    E(cmp_imm, 0, 0)
    E(b_cond, "mp_p", "eq")
    E(mov_reg, 6, 0)
    E(bl, L["c_cishift"])                                                # Shift: patchain's repeats, qmute's queued mutes
    E(cmp_imm, 0, 0)
    E(b_cond, "mp_p", "ne")
    E(bl, "c_msmix")
    E(cmp_imm, 0, 0)
    E(b_cond, "mp_p", "eq")                                               # Grid FX (7): its pads
    E(cmp_imm, 5, PAD_SOLO)
    E(b_cond, "mp_t", "ne")
    E(movs_imm, 0, 1)                                                     # pad 16 down: the choice anew; on to the stock (nothing)
    E(strb_imm, 0, 6, S_P16)
    E(movs_imm, 0, 0)
    E(strb_imm, 0, 6, S_CHOICE)
    E(b, "mp_p")
    a.label("mp_t")
    imm32(0, CTRL)
    E(raw, ldr_w(0, 0, O_PADS))
    E(lsls_imm, 0, 0, 16)                                                 # bit 15: pad 16 held
    E(b_cond, "mp_nh", "pl")
    E(ldrb_imm, 0, 6, S_P16)
    E(movs_imm, 1, 2)
    E(orrs_reg, 0, 1)
    E(strb_imm, 0, 6, S_P16)                                              # pad 16 used
    E(ldrb_imm, 0, 6, S_MODE)
    E(cmp_imm, 0, SOLO)
    E(b_cond, "mp_ns", "eq")                                              # a solo already: the first saved state stays
    E(cmp_imm, 0, FLIP)
    E(b_cond, "mp_sv", "ne")
    E(ldrb_imm, 1, 6, S_FLIP)
    E(cmp_imm, 1, 0)
    E(b_cond, "mp_ns", "ne")                                              # a flip with pads held: saved already
    a.label("mp_sv")
    E(bl, "c_msget")
    E(strb_imm, 0, 6, S_SAVED)
    a.label("mp_ns")
    E(movs_imm, 0, SOLO)
    E(strb_imm, 0, 6, S_MODE)
    E(movs_imm, 0, 0)
    E(strb_imm, 0, 6, S_FLIP)
    E(ldrb_imm, 7, 6, S_CHOICE)
    E(movs_imm, 0, 1)
    E(lsls_reg, 0, 5)
    E(orrs_reg, 7, 0)
    E(strb_imm, 7, 6, S_CHOICE)
    E(mov_reg, 0, 7)
    E(b, "mp_ap")
    a.label("mp_nh")                                                      # a flip: the pads held sound
    E(ldrb_imm, 0, 6, S_MODE)
    E(cmp_imm, 0, FLIP)
    E(b_cond, "mp_p", "ne")
    E(ldrb_imm, 7, 6, S_FLIP)
    E(cmp_imm, 7, 0)
    E(b_cond, "mp_fh", "ne")
    E(bl, "c_msget")
    E(strb_imm, 0, 6, S_SAVED)
    a.label("mp_fh")
    E(movs_imm, 0, 1)
    E(lsls_reg, 0, 5)
    E(orrs_reg, 7, 0)
    E(strb_imm, 7, 6, S_FLIP)
    E(mov_reg, 0, 7)
    a.label("mp_ap")
    E(movs_imm, 1, 0xFF)
    E(eors_reg, 0, 1)
    E(bl, "c_msset")
    E(add_sp_imm, 12)
    E(pop_list, [4, 5, 6, 7], pc=True)
    a.label("mp_p")
    E(raw, popw([0, 1, 2, 4, 5, 6, 7], lr=True))
    a.label("mp_f")
    E(b_w, prev["pad"])

    # ---- c_msled (the LED task's calls: ctrl, frame): the chain; pad 16 let go; the flip pads let go; pad 16's LED
    a.label("c_msled")
    E(push_list, [3, 4, 5, 6, 7], lr=True)
    E(mov_reg, 4, 1)
    E(bl, prev["led"])
    E(bl, "c_msram")
    E(cmp_imm, 0, 0)
    E(b_cond, "ml_x", "eq")
    E(mov_reg, 6, 0)
    E(bl, "c_msmix")
    E(mov_reg, 5, 0)                                                      # r5 = the Mixer on the screen (mode 2)
    imm32(0, CTRL)
    E(raw, ldr_w(7, 0, O_PADS))                                           # r7 = the pads held
    E(ldrb_imm, 0, 6, S_P16)
    E(lsls_imm, 1, 0, 31)
    E(b_cond, "ml_r", "pl")                                               # pad 16 not down
    E(lsls_imm, 1, 7, 16)
    E(b_cond, "ml_r", "mi")                                               # still held
    E(movs_imm, 1, 0)
    E(strb_imm, 1, 6, S_P16)
    E(lsls_imm, 1, 0, 30)
    E(b_cond, "ml_r", "mi")                                               # used with a track pad: nothing more
    E(cmp_imm, 5, 0)
    E(b_cond, "ml_r", "eq")                                               # let go by a view change (the stock releases held pads): no tap
    E(ldrb_imm, 0, 6, S_MODE)
    E(cmp_imm, 0, 0)
    E(b_cond, "ml_lv", "ne")
    E(movs_imm, 0, FLIP)                                                  # a tap with nothing on: flip
    E(strb_imm, 0, 6, S_MODE)
    E(b, "ml_r")
    a.label("ml_lv")
    E(cmp_imm, 0, SOLO)
    E(b_cond, "ml_rs", "eq")
    E(ldrb_imm, 1, 6, S_FLIP)
    E(cmp_imm, 1, 0)
    E(b_cond, "ml_of", "eq")
    a.label("ml_rs")
    E(ldrb_imm, 0, 6, S_SAVED)                                            # the mutes before
    E(bl, "c_msset")
    a.label("ml_of")
    E(movs_imm, 0, 0)
    E(strb_imm, 0, 6, S_MODE)
    E(strb_imm, 0, 6, S_FLIP)
    a.label("ml_r")
    E(ldrb_imm, 0, 6, S_MODE)
    E(cmp_imm, 0, FLIP)
    E(b_cond, "ml_l", "ne")                                               # a flip: pads let go
    E(ldrb_imm, 3, 6, S_FLIP)
    E(cmp_imm, 3, 0)
    E(b_cond, "ml_l", "eq")
    E(mov_reg, 0, 3)
    E(ands_reg, 0, 7)
    E(cmp_reg, 0, 3)
    E(b_cond, "ml_l", "eq")
    E(strb_imm, 0, 6, S_FLIP)
    E(cmp_imm, 0, 0)
    E(b_cond, "ml_pt", "ne")
    E(ldrb_imm, 0, 6, S_SAVED)                                            # the last one: the mixer as it was
    E(b, "ml_st")
    a.label("ml_pt")
    E(movs_imm, 1, 0xFF)
    E(eors_reg, 0, 1)
    a.label("ml_st")
    E(bl, "c_msset")
    a.label("ml_l")                                                       # the LED: the Mixer on the screen, its mode 2, no Shift
    E(cmp_imm, 5, 0)
    E(b_cond, "ml_x", "eq")
    E(bl, L["c_cishift"])
    E(cmp_imm, 0, 0)
    E(b_cond, "ml_x", "ne")
    E(movs_imm, 1, COL_ON)
    E(lsls_imm, 0, 7, 16)
    E(b_cond, "ml_w", "mi")                                               # held: bright
    E(ldrb_imm, 0, 6, S_MODE)
    E(cmp_imm, 0, SOLO)
    E(b_cond, "ml_w", "eq")
    E(movs_imm, 1, COL_FLIP)
    E(cmp_imm, 0, FLIP)
    E(b_cond, "ml_w", "eq")
    E(movs_imm, 1, COL_OFF)
    a.label("ml_w")
    E(strh_imm, 1, 4, 2 * PAD_SOLO)
    a.label("ml_x")
    E(pop_list, [3, 4, 5, 6, 7], pc=True)

    # ---- c_msload (the end of «apply the record», in front of its chain): either mode off, nothing restored
    a.label("c_msload")
    E(push_list, [0, 1, 2, 3, 4], lr=True)
    E(bl, "c_msram")
    E(cmp_imm, 0, 0)
    E(b_cond, "mo_x", "eq")
    E(movs_imm, 1, 0)
    E(strb_imm, 1, 0, S_MODE)
    E(strb_imm, 1, 0, S_P16)
    E(strb_imm, 1, 0, S_FLIP)
    a.label("mo_x")
    E(raw, popw([0, 1, 2, 3, 4], lr=True))
    E(b_w, prev["load"])

    if opts.get("recall"):
        # ---- c_msrcl (0x08038904, Mute Recall about to write the scene's mutes): a solo ends, a flip's held pads are forgotten
        a.label("c_msrcl")
        E(push_list, [4, 5, 6], lr=True)                                  # the stock's own first two instructions
        E(mov_reg, 4, 0)
        E(bl, "c_msram")
        E(cmp_imm, 0, 0)
        E(b_cond, "mc_x", "eq")
        E(ldrb_imm, 1, 0, S_MODE)
        E(cmp_imm, 1, SOLO)
        E(b_cond, "mc_f", "ne")
        E(movs_imm, 1, 0)
        E(strb_imm, 1, 0, S_MODE)
        a.label("mc_f")
        E(movs_imm, 1, 0)
        E(strb_imm, 1, 0, S_FLIP)
        a.label("mc_x")
        E(b_w, RECALL_CONT)

    if opts.get("scene"):
        # ---- c_msscs (0x0803651E: the scene's mute word committed; r0 = the store, r4 = the scene): the mutes before while ours are forced
        a.label("c_msscs")
        E(push_list, [0, 4, 5], lr=True)
        E(bl, "c_msram")
        E(cmp_imm, 0, 0)
        E(b_cond, "mx_x", "eq")
        E(ldrb_imm, 5, 0, S_SAVED)
        E(bl, "c_msforce")
        E(cmp_imm, 0, 0)
        E(b_cond, "mx_x", "eq")
        E(ldr_sp, 0, 0)
        E(mov_reg, 1, 4)
        E(bl, WPTR)                                                       # written already: the same pending word
        E(ldr_imm, 1, 0, 0)
        E(lsrs_imm, 1, 1, 8)
        E(lsls_imm, 1, 1, 8)
        E(orrs_reg, 1, 5)
        E(str_imm, 1, 0, 0)
        a.label("mx_x")
        E(raw, popw([0, 4, 5], lr=True))
        E(b_w, COMMIT)

    if opts.get("psave"):
        # ---- c_mssv (the project save's call, in front of its chain; arguments on the stack too): the record's mute bytes = the mutes before
        a.label("c_mssv")
        E(push_list, [0, 1, 2, 3, 4], lr=True)
        E(bl, "c_msram")
        E(cmp_imm, 0, 0)
        E(b_cond, "mv_x", "eq")
        E(ldrb_imm, 4, 0, S_SAVED)
        E(bl, "c_msforce")
        E(cmp_imm, 0, 0)
        E(b_cond, "mv_x", "eq")
        imm32(0, REC)
        E(ldr_imm, 0, 0, 0)
        imm32(1, REC_MUTES)
        E(raw, h(0x1840))                                                 # adds r0, r0, r1
        E(movs_imm, 1, 0)
        a.label("mv_l")
        E(mov_reg, 2, 4)
        E(lsrs_reg, 2, 1)
        E(movs_imm, 3, 1)
        E(ands_reg, 2, 3)
        E(raw, h(0x5442))                                                 # strb r2, [r0, r1]
        E(adds_imm8, 1, 1)
        E(cmp_imm, 1, 8)
        E(b_cond, "mv_l", "lo")
        a.label("mv_x")
        E(raw, popw([0, 1, 2, 3, 4], lr=True))
        E(b_w, prev["save"])
    return a.assemble()


def install(img, report, base_addr):
    """Append the code; slot 0 of the Mixer's vtable, the LED task's calls (before ledslim, which flattens the head), the end of «apply the
    record», the recall's entry, the scene save's commit, the project save's call."""
    import rhbuild
    BASE = rhbuild.BASE
    assert "ledslim" not in report, "mixsolo: its LED head goes in before ledslim"
    assert not ({"icprobe", "stallprof"} & set(report)), "mixsolo: its RAM is the diagnostic builds'"
    lab = lambda m, k: int(report[m]["labels"][k], 16)                     # noqa: E731
    L = dict(c_ciok=lab("countin", "c_ciok"), c_cishift=lab("countin", "c_cishift"), c_rram=lab("rhstate", "c_rram"))
    opts = dict(recall=True, scene=True, psave=True)
    u = lambda a_: int.from_bytes(bytes(img[a_ - BASE:a_ - BASE + 4]), "little")   # noqa: E731
    prev = dict(pad=u(MIX_VT) & ~1, led=rhbuild.bl_target(img, CI.LED_CALLS[0]), load=rhbuild.bw_target(img, LOAD_TAIL))
    if opts["psave"]:
        prev["save"] = rhbuild.bl_target(img, SAVE_CALL)
    assert all(rhbuild.bl_target(img, c) == prev["led"] for c in CI.LED_CALLS)
    code, labels = arm_code(base_addr, L, prev, opts)
    img += bytes([0xFF]) * (base_addr - BASE - len(img)) + code
    while len(img) % 4:
        img += bytes([0xFF])
    rhbuild.patch_word(img, MIX_VT, prev["pad"] | 1, labels["c_mspad"] | 1)
    for c in CI.LED_CALLS:
        rhbuild.patch(img, c, f"bl #{prev['led']:#x}", bl(c, labels["c_msled"]))
    rhbuild.patch(img, LOAD_TAIL, f"b.w #{prev['load']:#x}", b_w(LOAD_TAIL, labels["c_msload"]))
    if opts["recall"]:
        rhbuild.patch(img, RECALL, RECALL_HEAD, b_w(RECALL, labels["c_msrcl"]))
    if opts["scene"]:
        rhbuild.patch(img, SCN_COMMIT, f"bl #{COMMIT:#x}", bl(SCN_COMMIT, labels["c_msscs"]))
    if opts["psave"]:
        rhbuild.patch(img, SAVE_CALL, f"bl #{prev['save']:#x}", bl(SAVE_CALL, labels["c_mssv"]))
    report["mixsolo"] = dict(prev={k: hex(v) for k, v in prev.items()}, prev_led=hex(prev["led"]), ram=hex(RAM),
                             opts=sorted(k for k, v in opts.items() if v),
                             labels={k: hex(v) for k, v in labels.items() if k.startswith("c_")})
    return labels, code
