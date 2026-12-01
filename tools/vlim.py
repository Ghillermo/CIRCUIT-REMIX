"""A voice limiter on DSP core 0's time (MIT; RH133; CIRCUIT-HACKS' vguard of Beta 3.42, docs/PENDIENTES_HACKS.md n.º 11: when the DSP runs
out of time, release the weakest voice).  Our own code for the Rhythm: on the Tracks the ARM allocates the voices and reads the output ring;
here poly0 allocates them in core 0 and polycap already measures core 0's room, so this is a policy on that.

The signal (once per LED frame, from esel's c_esos2, which has just read poly0's H = the idle passes of core 0's main loop, a 16-block
average where a stalled block counts 0: polycap 3):
  * EMERG: H < H_EMERG, or (with H < H_PROBE) one read of the pass counter X:$5230 above poly0's MAXP: no block finished for ≈ 4.5 periods
    (MIXG clears it once a block), a stalled lap;
  * SHED: H < H_SHED on two frames running; not while esel's 2x governor has a slot at 2x or is waiting (it drops 2x first, at H < 60).
  * at most one voice every GAP ms (GAP_E on EMERG); WARM frames after a pause of the LED frames (a boot, a DSP reload, a stall) or a PCM
    upload's bulk interval (bulkflag) before any reading counts.
The voice (only slots of the poly / unison tracks, fmpage's R_POLY; a mono track's only voice is never cut): the lowest score, the higher
slot on a tie:
  * a released VA voice (S_GATE 0, not resting): its VCA >> 11;  * a released FM voice not yet shed: $1000;
  * a held voice (its age X:$5218 + s: older first) only in unison (never its track's first slot) or when its track holds two or more (a
    latched chord); a single played note is never cut (the ARM sends a note-off before each note-on of a poly track).
The release (c_gpw, core 0): S_GATE 0 and S_STG IDLE (env2's IDLE: S_LIN 0, e_vca ramps the VCA to 0 in the next block, then the slot's
resting early-out: no click, no time); an FM voice first its 8 operators' OFS = 16 octaves (−96 dB through the AMP smoothing), two frames
later each operator's stage 5 then its level 0 (every AMP 0 = resting: no loop; the next note's trigger resets them).  Checked on the next
frames: a new note on the slot (its gate back, or FM's OFS rewritten by its trigger) = left alone; a lost write = written again (3 tries).
The cap afterwards (the voices the DSP can run with this project):
  * poly: the track's first slot's cost for poly0's pqa (esel's turn: X:$525C + $40 s) = CAPC passes: a resting voice opens only with
    H > CAPC + MARGIN, else a new note takes the track's oldest sounding voice;
  * unison: the shed slot freed (its C_TRK 0 written first, then fmpage's c_plfree): the track plays on fewer slots;
  * no 2x granted while capping or within RELAX_MS of a shed;  RELAX_MS with nothing shed: one track uncapped, or one slot borrowed back
    (fmpage's c_plon for that slot), when H >= its cost + RELAX_M.
RAM VL (rhstate's second block, zeroed at each boot: all zero = idle): + 0 CAP (bit t), + 1 BAN (bit s), + 2 PEND (slot + 1 | 8 FM | 16
unison | tries << 5), + 3 LOWN, + 4 the last shed (ms), + 8 the last relax, + 12 BAN's owners (u16, a nibble a slot: track + 1), + 14 the
last frame (ms, low 16 bits), + 16 WARM, + 17 voices shed (saturates), + 18 FM's frames to phase 2, + 19 the pending slot's track + 1.
No stock hook, no DSP code: esel's three stubs (c_esvt, c_esvb, c_esvc) -> b.w here.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from thumb import (Asm, add_sp_imm, adds_imm8, adds_reg, ands_reg, b, b_cond, b_w, bics_reg, bl, cmp_imm, cmp_reg, h, ldr_imm, ldr_sp,  # noqa: E402
                   ldrb_imm, ldrh_imm, lsls_imm, lsls_reg, lsrs_imm, lsrs_reg, mov_reg, movs_imm, movt, movw, muls, orrs_reg, pop_list,
                   push_list, raw, str_imm, strb_imm, strh_imm, sub_sp_imm, subs_imm8, subs_reg, ldrb_w, strb_w)
import fxseq as FX  # noqa: E402

VL = FX.FXR + 548                                         # after fxseq's PG (FXR + 544, 2 B), inside modmx's old room (FXR + 776)
(V_CAP, V_BAN, V_PEND, V_LOWN, V_SHED, V_RLX, V_OWN, V_LAST, V_WARM, V_N, V_P2, V_PT) = (0, 1, 2, 3, 4, 8, 12, 14, 16, 17, 18, 19)
V_LEN = 20
HAL_TICK = 0x20006F3C
H_EMERG, H_PROBE, H_SHED = 2, 200, 8                      # passes (poly0's H)
LOW_FRAMES = 2                                            # frames below H_SHED before a shed
GAP, GAP_E = 30, 12                                       # ms between two sheds (EMERG)
WARM, PAUSE = 64, 100                                     # frames to wait; a pause of the LED frames longer than PAUSE ms restarts it
RELAX_MS, RELAX_M = 2000, 40                              # nothing shed for RELAX_MS: one step back, with H >= its cost + RELAX_M
CAPC = 510                                                # passes: a capped track's first slot's cost (pqa: H > CAPC + MARGIN to open)
OFS_SHED = 0x100000                                       # FM: 16 octaves of attenuation (1/65536 octave)
FM_P2 = 2                                                 # frames from FM's OFS to its stages 5 / levels 0
TRIES = 3


def ram():
    assert VL >= FX.PG + 2 and VL + V_LEN <= FX.FXR + 776 and VL % 4 == 0, "vlim: its RAM out of FXR's free room"
    return VL


def arm_code(base, L):
    import esel as ES
    import fm8c0 as F8C
    import fmpage as FP
    import poly0 as PO
    import rhstate
    import synth0 as S
    import synthpage as SY
    ram()
    a = Asm(base)
    E = a.emit
    zc = [0]
    BULK = rhstate.ST2 + rhstate.OFF2["bulkflag"][0]

    def imm32(rd, v):
        E(movw, rd, v & 0xFFFF)
        E(movt, rd, (v >> 16) & 0xFFFF)

    def bc(target, cond):
        zc[0] += 1
        n = f"_v{zc[0]}"
        inv = dict(eq="ne", ne="eq", lo="hs", hs="lo", hi="ls", ls="hi", lt="ge", ge="lt", gt="le", le="gt", mi="pl", pl="mi", cc="cs", cs="cc")
        E(b_cond, n, inv[cond])
        E(b, target)
        a.label(n)

    def yaddr(rd, rs, field, x=False):                     # rd = core 0's address of slot rs's field (Y: | $8000)
        E(lsls_imm, rd, rs, 6)
        E(movw, 3 if rd != 3 else 2, (0 if x else 0x8000) | (S.Y0 + field))
        E(adds_reg, rd, rd, 3 if rd != 3 else 2)

    def opaddr(rd, rs, field, k):                          # rd = X:FB0 + $200 s + OP0 + OPS k + field (slot rs; rd != r3)
        E(lsls_imm, rd, rs, 9)
        E(movw, 3, F8C.FB0 + F8C.OP0 + F8C.OPS * k + field)
        E(adds_reg, rd, rd, 3)

    # ---- c_vlrd(r1 = core 0 address) -> r0 = the word; c_vlwr(r0 = word, r1 = address): core 0; clobber r0-r3, r12
    a.label("c_vlrd")
    E(push_list, [4], lr=True)
    E(movs_imm, 0, 0)
    E(bl, L["c_d16r"])
    E(lsrs_imm, 0, 0, 8)
    E(pop_list, [4], pc=True)
    a.label("c_vlwr")
    E(movs_imm, 2, 0)
    E(b_w, L["c_gpw"])

    # ---- c_vlent(r0 = slot) -> r0 = its track + 1 (synthpage's block; 0 free / no block); clobbers r1-r3
    a.label("c_vlent")
    E(push_list, [4], lr=True)
    E(mov_reg, 4, 0)
    E(bl, L["c_syb"])
    E(cmp_imm, 0, 0)
    E(b_cond, "en_x", "eq")
    E(movs_imm, 1, SY.SL)
    E(muls, 1, 4)
    E(adds_reg, 0, 0, 1)
    E(ldrb_imm, 0, 0, 2)
    a.label("en_x")
    E(pop_list, [4], pc=True)

    # ---- c_vlok() -> r0 = 1 when esel may grant a slot 2x (keeps r4-r7)
    a.label("c_vlok")
    imm32(2, VL)
    E(ldrh_imm, 0, 2, V_CAP)                              # CAP | BAN
    E(cmp_imm, 0, 0)
    E(b_cond, "ok_n", "ne")
    E(ldrb_imm, 0, 2, V_N)
    E(cmp_imm, 0, 0)
    E(b_cond, "ok_y", "eq")
    imm32(0, HAL_TICK)
    E(ldr_imm, 0, 0, 0)
    E(ldr_imm, 1, 2, V_SHED)
    E(subs_reg, 0, 0, 1)
    E(movw, 1, RELAX_MS)
    E(cmp_reg, 0, 1)
    E(b_cond, "ok_n", "lo")
    a.label("ok_y")
    E(movs_imm, 0, 1)
    E(raw, h(0x4770))
    a.label("ok_n")
    E(movs_imm, 0, 0)
    E(raw, h(0x4770))

    # ---- c_vlcost(r0 = cost, r1 = slot) -> r0 = CAPC for a capped poly track's first slot, else the cost (keeps r4-r7)
    a.label("c_vlcost")
    E(push_list, [4, 5, 6], lr=True)
    E(mov_reg, 4, 0)
    E(mov_reg, 5, 1)
    imm32(0, VL)
    E(ldrb_imm, 6, 0, V_CAP)
    E(cmp_imm, 6, 0)
    E(b_cond, "co_x", "eq")
    E(mov_reg, 0, 5)
    E(bl, "c_vlent")
    E(subs_imm8, 0, 1)
    E(b_cond, "co_x", "lo")
    E(mov_reg, 1, 6)
    E(lsrs_reg, 1, 0)
    E(lsrs_imm, 1, 1, 1)
    E(b_cond, "co_x", "cc")                               # its track not capped
    E(bl, L["c_syslot"])
    E(cmp_reg, 0, 5)
    E(b_cond, "co_x", "ne")                               # not its first slot
    E(movw, 4, CAPC)
    a.label("co_x")
    E(mov_reg, 0, 4)
    E(pop_list, [4, 5, 6], pc=True)

    # ---- c_vltick(r0 = H in passes, r1 = ESR): the frame (esel's c_esos2, READY); keeps r4-r7.  r4 = VL, r5 = now, r6 = ESR, r7 = H
    a.label("c_vltick")
    E(push_list, [4, 5, 6, 7], lr=True)
    E(mov_reg, 7, 0)
    E(mov_reg, 6, 1)
    imm32(4, VL)
    imm32(0, HAL_TICK)
    E(ldr_imm, 5, 0, 0)
    E(ldrh_imm, 0, 4, V_LAST)                             # a pause of the frames: WARM again
    E(subs_reg, 0, 5, 0)
    E(lsls_imm, 0, 0, 16)
    E(lsrs_imm, 0, 0, 16)
    E(strh_imm, 5, 4, V_LAST)
    E(cmp_imm, 0, PAUSE)
    E(b_cond, "tk_w1", "ls")
    E(movs_imm, 0, 0)
    E(strb_w, 0, 4, V_WARM)
    a.label("tk_w1")
    imm32(0, BULK)
    E(ldrb_imm, 0, 0, 0)
    E(cmp_imm, 0, 0)
    E(b_cond, "tk_w2", "eq")
    E(movs_imm, 0, 0)
    E(strb_w, 0, 4, V_WARM)
    E(b, "tk_x0")
    a.label("tk_w2")
    E(ldrb_w, 0, 4, V_WARM)
    E(cmp_imm, 0, WARM)
    E(b_cond, "tk_w3", "hs")
    E(adds_imm8, 0, 1)
    E(strb_w, 0, 4, V_WARM)
    a.label("tk_x0")
    E(b, "tk_x")
    a.label("tk_w3")
    # ---- stale state: CAP within poly and not unison; BAN's slots still free and their owners still in unison
    E(bl, L["c_fmram"])
    E(cmp_imm, 0, 0)
    bc("tk_x", "eq")
    E(ldrb_w, 0, 0, FP.R_POLY)
    E(ldrb_w, 1, 6, ES.O_UNI)
    E(ldrb_imm, 2, 4, V_CAP)
    E(ands_reg, 2, 0)
    E(bics_reg, 2, 1)
    E(strb_imm, 2, 4, V_CAP)
    E(ands_reg, 1, 0)                                     # r1 = poly & unison
    E(push_list, [0, 1, 7])                               # [sp] poly, [sp + 4] poly & unison; r7 = s
    E(movs_imm, 7, 0)
    a.label("tk_bl")                                      # a BAN bit kept only while its owner is in unison and the slot is free
    E(ldrb_imm, 0, 4, V_BAN)
    E(lsrs_reg, 0, 7)
    E(lsrs_imm, 0, 0, 1)
    E(b_cond, "tk_bn", "cc")
    E(ldrh_imm, 0, 4, V_OWN)
    E(lsls_imm, 1, 7, 2)
    E(lsrs_reg, 0, 1)
    E(movs_imm, 1, 15)
    E(ands_reg, 0, 1)
    E(subs_imm8, 0, 1)
    E(b_cond, "tk_bc", "lo")
    E(ldr_sp, 1, 4)
    E(lsrs_reg, 1, 0)
    E(lsrs_imm, 1, 1, 1)
    E(b_cond, "tk_bc", "cc")
    E(mov_reg, 0, 7)
    E(bl, "c_vlent")
    E(cmp_imm, 0, 0)
    E(b_cond, "tk_bn", "eq")
    a.label("tk_bc")
    E(mov_reg, 0, 7)
    E(bl, "c_vlunban")
    a.label("tk_bn")
    E(adds_imm8, 7, 1)
    E(cmp_imm, 7, ES.NSL)
    E(b_cond, "tk_bl", "lo")
    E(pop_list, [0, 1, 7])
    E(cmp_imm, 0, 0)
    E(b_cond, "tk_p", "ne")
    E(strb_imm, 0, 4, V_LOWN)                             # no poly track: nothing to do
    E(strb_imm, 0, 4, V_PEND)
    E(b, "tk_x")
    a.label("tk_p")
    E(ldrb_imm, 0, 4, V_PEND)
    E(cmp_imm, 0, 0)
    E(b_cond, "tk_cl", "eq")
    E(bl, "c_vlpend")
    E(b, "tk_x")
    # ---- classify
    a.label("tk_cl")
    E(cmp_imm, 7, H_EMERG)
    E(b_cond, "tk_em", "lo")
    E(cmp_imm, 7, H_PROBE)
    E(b_cond, "tk_lo", "hs")
    E(movw, 1, PO.PC)                                     # the pass counter (X): a stalled lap
    E(bl, "c_vlrd")
    E(movw, 1, PO.MAXP)
    E(cmp_reg, 0, 1)
    E(b_cond, "tk_em", "hi")
    a.label("tk_lo")
    E(ldrb_imm, 0, 4, V_LOWN)
    E(cmp_imm, 7, H_SHED)
    E(b_cond, "tk_l1", "lo")
    E(movs_imm, 0, 0)
    E(strb_imm, 0, 4, V_LOWN)
    E(b, "tk_rx")
    a.label("tk_l1")
    E(cmp_imm, 0, 255)
    E(b_cond, "tk_l2", "hs")
    E(adds_imm8, 0, 1)
    E(strb_imm, 0, 4, V_LOWN)
    a.label("tk_l2")
    E(cmp_imm, 0, LOW_FRAMES)
    bc("tk_x", "lo")
    E(ldrb_w, 0, 6, ES.O_OSENT)                           # esel's governor first
    E(ldrb_w, 1, 6, ES.O_OSW)
    E(orrs_reg, 0, 1)
    bc("tk_x", "ne")
    E(movs_imm, 2, GAP)
    E(b, "tk_gp")
    a.label("tk_em")
    E(movs_imm, 2, GAP_E)
    a.label("tk_gp")
    E(ldr_imm, 0, 4, V_SHED)
    E(subs_reg, 0, 5, 0)
    E(cmp_reg, 0, 2)
    bc("tk_x", "lo")
    E(bl, "c_vlpick")
    E(subs_imm8, 0, 1)
    bc("tk_x", "lo")
    E(bl, "c_vlshed")
    E(b, "tk_x")
    # ---- relax: RELAX_MS since the last shed and the last relax
    a.label("tk_rx")
    E(ldrh_imm, 0, 4, V_CAP)
    E(cmp_imm, 0, 0)
    bc("tk_x", "eq")
    E(movw, 2, RELAX_MS)
    E(ldr_imm, 0, 4, V_SHED)
    E(subs_reg, 0, 5, 0)
    E(cmp_reg, 0, 2)
    bc("tk_x", "lo")
    E(ldr_imm, 0, 4, V_RLX)
    E(subs_reg, 0, 5, 0)
    E(cmp_reg, 0, 2)
    bc("tk_x", "lo")
    E(bl, "c_vlrelax")
    a.label("tk_x")
    E(pop_list, [4, 5, 6, 7], pc=True)

    # ---- c_vlunban(r0 = slot; r4 = VL): its BAN bit and owner nibble cleared; clobbers r0-r2
    a.label("c_vlunban")
    E(movs_imm, 1, 1)
    E(lsls_reg, 1, 0)
    E(ldrb_imm, 2, 4, V_BAN)
    E(bics_reg, 2, 1)
    E(strb_imm, 2, 4, V_BAN)
    E(lsls_imm, 0, 0, 2)
    E(movs_imm, 1, 15)
    E(lsls_reg, 1, 0)
    E(ldrh_imm, 2, 4, V_OWN)
    E(bics_reg, 2, 1)
    E(strh_imm, 2, 4, V_OWN)
    E(raw, h(0x4770))

    # ---- c_vlpick(r6 = ESR) -> r0 = the voice to shed + 1 (0 none).  Frame: [sp + 4 s] slot s's score (-1 none), [sp + 16 + s] its track,
    # r4 = s, r5 = held once (bits 0-7) | held twice (bits 8-15), r7 = poly, r6 = ESR
    a.label("c_vlpick")
    E(push_list, [4, 5, 6, 7], lr=True)
    E(sub_sp_imm, 24)
    E(bl, L["c_fmram"])
    E(ldrb_w, 7, 0, FP.R_POLY)
    E(movs_imm, 5, 0)
    E(movs_imm, 4, ES.NSL - 1)
    a.label("pk_l")
    E(movs_imm, 0, 0)
    E(subs_imm8, 0, 1)
    E(lsls_imm, 1, 4, 2)
    E(raw, h(0x4469))                                     # add r1, sp
    E(str_imm, 0, 1, 0)                                   # no score
    E(mov_reg, 0, 4)
    E(bl, "c_vlent")
    E(raw, h(0x4669))                                     # mov r1, sp
    E(adds_reg, 1, 1, 4)
    E(strb_imm, 0, 1, 16)                                 # its track + 1
    E(subs_imm8, 0, 1)
    bc("pk_n", "lo")
    E(mov_reg, 1, 7)
    E(lsrs_reg, 1, 0)
    E(lsrs_imm, 1, 1, 1)
    bc("pk_n", "cc")                                      # not a poly / unison track
    E(ldrb_w, 1, 6, ES.O_UNI)
    E(lsrs_reg, 1, 0)
    E(lsrs_imm, 1, 1, 1)
    E(b_cond, "pk_g", "cc")
    E(bl, L["c_syslot"])                                  # unison: never its first slot
    E(cmp_reg, 0, 4)
    bc("pk_n", "eq")
    a.label("pk_g")
    yaddr(1, 4, S.S_GATE)
    E(bl, "c_vlrd")
    E(push_list, [0])                                     # [sp] the gate
    E(mov_reg, 0, 4)
    E(bl, L["c_fmon"])
    E(cmp_imm, 0, 0)
    E(b_cond, "pk_va", "eq")
    E(pop_list, [0])
    E(cmp_imm, 0, 0)
    E(b_cond, "pk_hd", "ne")
    opaddr(1, 4, F8C.F_OFS, 0)                            # FM released: not already shed
    E(bl, "c_vlrd")
    imm32(1, OFS_SHED)
    E(cmp_reg, 0, 1)
    bc("pk_n", "eq")
    E(movw, 0, 0x1000)
    E(b, "pk_st")
    a.label("pk_va")
    yaddr(1, 4, S.S_STG)
    E(bl, "c_vlrd")
    E(cmp_imm, 0, S.IDLE)
    E(pop_list, [0])
    bc("pk_n", "eq")                                      # resting
    E(cmp_imm, 0, 0)
    E(b_cond, "pk_hd", "ne")
    yaddr(1, 4, S.S_VCA)                                  # VA released: its level
    E(bl, "c_vlrd")
    E(lsrs_imm, 0, 0, 11)
    E(b, "pk_st")
    a.label("pk_hd")                                      # held: $8000 + 255 - min(age, 255); counted for its track
    E(raw, h(0x4669))
    E(adds_reg, 1, 1, 4)
    E(ldrb_imm, 0, 1, 16)
    E(subs_imm8, 0, 1)
    E(movs_imm, 1, 1)
    E(lsls_reg, 1, 0)
    E(mov_reg, 2, 5)
    E(ands_reg, 2, 1)
    E(lsls_imm, 2, 2, 8)
    E(orrs_reg, 5, 2)                                     # held twice
    E(orrs_reg, 5, 1)                                     # held once
    E(movw, 1, PO.AGE)
    E(adds_reg, 1, 1, 4)
    E(bl, "c_vlrd")
    E(cmp_imm, 0, 255)
    E(b_cond, "pk_a", "ls")
    E(movs_imm, 0, 255)
    a.label("pk_a")
    E(movw, 1, 0x80FF)
    E(subs_reg, 0, 1, 0)
    a.label("pk_st")
    E(lsls_imm, 1, 4, 2)
    E(raw, h(0x4469))
    E(str_imm, 0, 1, 0)
    a.label("pk_n")
    E(subs_imm8, 4, 1)
    bc("pk_l", "pl")
    # the lowest: a held one only in unison or with its track held twice; strict, from slot 3 down (a tie: the higher slot)
    E(movs_imm, 0, 0)                                     # r0 = the choice + 1
    E(movs_imm, 2, 0)
    E(subs_imm8, 2, 1)                                    # r2 = the best score
    E(movs_imm, 4, ES.NSL - 1)
    a.label("pc_l")
    E(lsls_imm, 1, 4, 2)
    E(raw, h(0x4469))
    E(ldr_imm, 3, 1, 0)
    E(cmp_reg, 3, 2)
    E(b_cond, "pc_n", "hs")
    E(movw, 1, 0x8000)
    E(cmp_reg, 3, 1)
    E(b_cond, "pc_t", "lo")
    E(raw, h(0x4669))                                     # held: unison or twice
    E(adds_reg, 1, 1, 4)
    E(ldrb_imm, 1, 1, 16)
    E(subs_imm8, 1, 1)
    E(push_list, [0])
    E(ldrb_w, 0, 6, ES.O_UNI)
    E(lsrs_reg, 0, 1)
    E(lsrs_imm, 0, 0, 1)
    E(pop_list, [0])
    E(b_cond, "pc_t", "cs")
    E(push_list, [5])
    E(lsrs_imm, 5, 5, 8)
    E(lsrs_reg, 5, 1)
    E(lsrs_imm, 5, 5, 1)
    E(pop_list, [5])
    E(b_cond, "pc_n", "cc")
    a.label("pc_t")
    E(mov_reg, 2, 3)
    E(mov_reg, 0, 4)
    E(adds_imm8, 0, 1)
    a.label("pc_n")
    E(subs_imm8, 4, 1)
    E(b_cond, "pc_l", "pl")
    E(add_sp_imm, 24)
    E(pop_list, [4, 5, 6, 7], pc=True)

    # ---- c_vlshed(r0 = slot; r4 = VL, r5 = now, r6 = ESR): the release written, PEND, the cap
    a.label("c_vlshed")
    E(push_list, [7], lr=True)
    E(mov_reg, 7, 0)
    E(bl, "c_vlent")
    E(strb_imm, 0, 4, V_PT)
    E(movs_imm, 0, 1)
    E(adds_reg, 0, 0, 7)
    E(strb_imm, 0, 4, V_PEND)                             # slot + 1
    E(mov_reg, 0, 7)
    E(bl, L["c_fmon"])
    E(cmp_imm, 0, 0)
    E(b_cond, "sh_g", "eq")
    imm32(0, OFS_SHED)                                    # FM: every operator's OFS = 16 octaves
    E(movs_imm, 1, F8C.F_OFS)
    E(bl, "c_vlops")
    E(ldrb_imm, 0, 4, V_PEND)
    E(adds_imm8, 0, 8)
    E(strb_imm, 0, 4, V_PEND)
    E(movs_imm, 0, FM_P2)
    E(strb_imm, 0, 4, V_P2)
    a.label("sh_g")
    E(movs_imm, 0, 0)
    yaddr(1, 7, S.S_GATE)
    E(bl, "c_vlwr")
    E(movs_imm, 0, S.IDLE)
    yaddr(1, 7, S.S_STG)
    E(bl, "c_vlwr")
    E(str_imm, 5, 4, V_SHED)
    E(ldrb_imm, 0, 4, V_N)
    E(cmp_imm, 0, 255)
    E(b_cond, "sh_n", "hs")
    E(adds_imm8, 0, 1)
    E(strb_imm, 0, 4, V_N)
    a.label("sh_n")
    E(ldrb_imm, 0, 4, V_PT)                               # unison: freed afterwards; poly: its track capped
    E(subs_imm8, 0, 1)
    E(ldrb_w, 1, 6, ES.O_UNI)
    E(lsrs_reg, 1, 0)
    E(lsrs_imm, 1, 1, 1)
    E(b_cond, "sh_p", "cc")
    E(ldrb_imm, 0, 4, V_PEND)
    E(adds_imm8, 0, 16)
    E(strb_imm, 0, 4, V_PEND)
    E(b, "sh_x")
    a.label("sh_p")
    E(movs_imm, 1, 1)
    E(lsls_reg, 1, 0)
    E(ldrb_imm, 0, 4, V_CAP)
    E(orrs_reg, 0, 1)
    E(strb_imm, 0, 4, V_CAP)
    a.label("sh_x")
    E(pop_list, [7], pc=True)

    # ---- c_vlpend(r4 = VL): the shed slot checked; FM's phase 2; unison's slot freed when silent
    a.label("c_vlpend")
    E(push_list, [5, 6, 7], lr=True)
    E(ldrb_imm, 6, 4, V_PEND)
    E(movs_imm, 7, 7)
    E(ands_reg, 7, 6)
    E(subs_imm8, 7, 1)                                    # r7 = the slot
    E(mov_reg, 0, 7)
    E(bl, "c_vlent")
    E(ldrb_imm, 1, 4, V_PT)
    E(cmp_reg, 0, 1)
    bc("pd_ab", "ne")                                     # another track on the slot
    E(lsrs_imm, 0, 6, 4)
    bc("pd_va", "cc")                              # (bit 3: FM)
    opaddr(1, 7, F8C.F_OFS, 0)                            # FM: its trigger rewrote OFS = a new note
    E(bl, "c_vlrd")
    imm32(1, OFS_SHED)
    E(cmp_reg, 0, 1)
    bc("pd_ab", "ne")
    E(ldrb_imm, 0, 4, V_P2)
    E(cmp_imm, 0, 0)
    E(b_cond, "pd_f2", "eq")
    E(subs_imm8, 0, 1)
    E(strb_imm, 0, 4, V_P2)
    E(b, "pd_x")
    a.label("pd_f2")
    E(movs_imm, 0, 5)                                     # every stage 5 (done) before any level 0: env1 leaves a done operator alone
    E(movs_imm, 1, F8C.F_ST)
    E(bl, "c_vlops")
    E(movs_imm, 0, 0)
    E(movs_imm, 1, F8C.F_E)
    E(bl, "c_vlops")
    E(b, "pd_dn")
    a.label("pd_va")                                      # VA: resting and its VCA ramped to 0
    yaddr(1, 7, S.S_STG)
    E(bl, "c_vlrd")
    E(cmp_imm, 0, S.IDLE)
    E(b_cond, "pd_nr", "ne")
    yaddr(1, 7, S.S_EC)
    E(bl, "c_vlrd")
    E(cmp_imm, 0, 0)
    E(b_cond, "pd_x", "ne")                               # the ramp still running
    E(b, "pd_dn")
    a.label("pd_nr")
    yaddr(1, 7, S.S_GATE)
    E(bl, "c_vlrd")
    E(cmp_imm, 0, 0)
    bc("pd_ab", "ne")                                     # a new note
    E(adds_imm8, 6, 32)
    E(lsrs_imm, 0, 6, 5)
    E(cmp_imm, 0, TRIES)
    bc("pd_ab", "hs")
    E(strb_imm, 6, 4, V_PEND)
    E(movs_imm, 0, S.IDLE)                                # our write lost (the DSP's own stage write): again
    yaddr(1, 7, S.S_STG)
    E(bl, "c_vlwr")
    E(b, "pd_x")
    a.label("pd_dn")
    E(lsrs_imm, 0, 6, 5)
    bc("pd_ab", "cc")                              # (bit 4: unison) poly: done
    E(movs_imm, 0, 0)                                     # unison: C_TRK 0 first (no note lands), then fmpage frees the slot
    yaddr(1, 7, S.C_TRK)
    E(bl, "c_vlwr")
    E(mov_reg, 0, 7)
    E(bl, L["c_plfree"])
    E(movs_imm, 1, 1)
    E(lsls_reg, 1, 7)
    E(ldrb_imm, 0, 4, V_BAN)
    E(orrs_reg, 0, 1)
    E(strb_imm, 0, 4, V_BAN)
    E(lsls_imm, 1, 7, 2)
    E(ldrb_imm, 0, 4, V_PT)
    E(lsls_reg, 0, 1)
    E(ldrh_imm, 2, 4, V_OWN)
    E(orrs_reg, 2, 0)
    E(strh_imm, 2, 4, V_OWN)
    a.label("pd_ab")
    E(movs_imm, 0, 0)
    E(strb_imm, 0, 4, V_PEND)
    a.label("pd_x")
    E(pop_list, [5, 6, 7], pc=True)

    # ---- c_vlrelax(r4 = VL, r5 = now, r7 = H): one capped track uncapped, else one freed slot borrowed back, with H >= its cost + RELAX_M
    a.label("c_vlrelax")
    E(push_list, [5, 6, 7], lr=True)
    E(ldrb_imm, 0, 4, V_CAP)
    E(cmp_imm, 0, 0)
    E(b_cond, "rx_b", "eq")
    E(movs_imm, 6, 0)                                     # r6 = the lowest capped track
    a.label("rx_cl")
    E(mov_reg, 1, 0)
    E(lsrs_reg, 1, 6)
    E(lsrs_imm, 1, 1, 1)
    E(b_cond, "rx_ct", "cs")
    E(adds_imm8, 6, 1)
    E(b, "rx_cl")
    a.label("rx_ct")
    E(mov_reg, 0, 6)
    E(bl, L["c_syslot"])
    E(cmp_imm, 0, ES.NSL)
    E(b_cond, "rx_cu", "hs")                              # no slot: uncapped
    E(bl, "c_vlcls")
    E(cmp_reg, 7, 0)
    bc("rx_x", "lo")
    a.label("rx_cu")
    E(movs_imm, 1, 1)
    E(lsls_reg, 1, 6)
    E(ldrb_imm, 0, 4, V_CAP)
    E(bics_reg, 0, 1)
    E(strb_imm, 0, 4, V_CAP)
    E(b, "rx_ok")
    a.label("rx_b")
    E(ldrb_imm, 0, 4, V_BAN)
    E(cmp_imm, 0, 0)
    bc("rx_x", "eq")
    E(movs_imm, 6, 0)                                     # r6 = the lowest freed slot
    a.label("rx_bl")
    E(mov_reg, 1, 0)
    E(lsrs_reg, 1, 6)
    E(lsrs_imm, 1, 1, 1)
    E(b_cond, "rx_bt", "cs")
    E(adds_imm8, 6, 1)
    E(b, "rx_bl")
    a.label("rx_bt")
    E(ldrh_imm, 0, 4, V_OWN)                              # its owner t
    E(lsls_imm, 1, 6, 2)
    E(lsrs_reg, 0, 1)
    E(movs_imm, 1, 15)
    E(ands_reg, 0, 1)
    E(subs_imm8, 0, 1)
    E(push_list, [0])
    E(bl, L["c_syslot"])
    E(mov_reg, 5, 0)                                      # r5 = the owner's first slot p (c_plcopy's source)
    E(pop_list, [0])
    E(cmp_imm, 5, ES.NSL)
    E(b_cond, "rx_bu", "hs")                              # the owner has no slot: forgotten
    E(push_list, [0])
    E(mov_reg, 0, 5)
    E(bl, "c_vlcls")
    E(mov_reg, 1, 0)
    E(pop_list, [0])
    E(cmp_reg, 7, 1)
    bc("rx_x", "lo")
    E(mov_reg, 7, 0)                                      # r7 = t (H no longer needed)
    E(bl, L["c_syb"])                                     # the slot's track byte = t + 1 (it is free: the stale pass checked)
    E(cmp_imm, 0, 0)
    bc("rx_x", "eq")
    E(movs_imm, 1, SY.SL)
    E(muls, 1, 6)
    E(adds_reg, 1, 0, 1)
    E(adds_imm8, 7, 1)
    E(strb_imm, 7, 1, 2)
    E(bl, L["c_sysum"])
    E(mov_reg, 0, 6)
    E(bl, L["c_plcopy"])
    E(mov_reg, 0, 6)
    E(bl, L["c_sypend"])
    E(bl, L["c_fmram"])
    E(movs_imm, 1, 1)
    E(lsls_reg, 1, 6)
    E(ldrb_w, 2, 0, FP.R_BORR)
    E(orrs_reg, 2, 1)
    E(strb_w, 2, 0, FP.R_BORR)
    a.label("rx_bu")
    E(mov_reg, 0, 6)
    E(bl, "c_vlunban")
    a.label("rx_ok")
    imm32(0, HAL_TICK)
    E(ldr_imm, 0, 0, 0)
    E(str_imm, 0, 4, V_RLX)
    a.label("rx_x")
    E(pop_list, [5, 6, 7], pc=True)

    # ---- c_vlops(r0 = word, r1 = an operator's field; r7 = slot): the word into that field of the slot's 8 FM operators; clobbers r0-r3
    a.label("c_vlops")
    E(push_list, [4, 5, 6], lr=True)
    E(mov_reg, 4, 0)
    E(lsls_imm, 5, 7, 9)
    E(movw, 2, F8C.FB0 + F8C.OP0)
    E(adds_reg, 5, 5, 2)
    E(adds_reg, 5, 5, 1)
    E(movs_imm, 6, 8)
    a.label("op_l")
    E(mov_reg, 0, 4)
    E(mov_reg, 1, 5)
    E(bl, "c_vlwr")
    E(adds_imm8, 5, F8C.OPS)
    E(subs_imm8, 6, 1)
    E(b_cond, "op_l", "ne")
    E(pop_list, [4, 5, 6], pc=True)

    # ---- c_vlcls(r0 = slot) -> r0 = its cost + RELAX_M (esel's c_oscls); clobbers r1-r3
    a.label("c_vlcls")
    E(push_list, [4], lr=True)
    E(bl, L["c_oscls"])
    E(adds_imm8, 0, RELAX_M)
    E(pop_list, [4], pc=True)
    return a.assemble()


def install(img, report, base_addr):
    """Append the code; esel's stubs c_esvt / c_esvb / c_esvc (in c_esos2) -> b.w c_vltick / c_vlok / c_vlcost."""
    import rhbuild
    BASE = rhbuild.BASE
    lab = lambda m, k: int(report[m]["labels"][k], 16)                     # noqa: E731
    L = dict(c_d16r=lab("rdiag" if "rdiag" in report else "dsprd", "c_d16r"), c_gpw=lab("granpage", "c_gpw"),
             c_syb=lab("synthpage", "c_syb"), c_syslot=lab("synthpage", "c_syslot"), c_sysum=lab("synthpage", "c_sysum"),
             c_sypend=lab("synthpage", "c_sypend"), c_fmon=lab("fmpage", "c_fmon"), c_fmram=lab("fmpage", "c_fmram"),
             c_plfree=lab("fmpage", "c_plfree"), c_plcopy=lab("fmpage", "c_plcopy"), c_oscls=lab("esel", "c_oscls"))
    code, labels = arm_code(base_addr, L)
    img += bytes([0xFF]) * (base_addr - BASE - len(img)) + code
    while len(img) % 4:
        img += bytes([0xFF])
    for stub, text, to in (("c_esvt", "bx lr|nop", "c_vltick"), ("c_esvb", "movs r0, #1|bx lr", "c_vlok"),
                           ("c_esvc", "bx lr|nop", "c_vlcost")):
        at = lab("esel", stub)
        rhbuild.patch(img, at, text, b_w(at, labels[to]))
    report["vlim"] = dict(ram=hex(VL), labels={k: hex(v) for k, v in labels.items() if k.startswith("c_")})
    return labels, code
