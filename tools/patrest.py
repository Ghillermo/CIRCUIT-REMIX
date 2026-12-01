"""Clear + Duplicate in a track view = the pattern on the screen back as the card has it (MIT; RH108; CIRCUIT-HACKS' patrev of SC57.5 / Beta
5.60 for the Circuit Rhythm 5706; the user there, 2026-11-13: «On per-track views clear+mutate restores current pattern to the one saved in the
card», «Ask first», «All track views»).

  * Clear held + Duplicate (Shift not held) with a track's views on the screen (samples, Note, expanded Note, Velocity, Gate, Micro Step, Sample
    mode; not the Sidechain mode) asks: Duplicate's LED blinks white ~5 s; Clear + Duplicate again on the same track and pattern within that
    time = the pattern edited there (p0 of [its pattern object + 0x28]) read again from the loaded project's file (the pattern is at the same
    offset in the file as in the session record) into the stock's shared 4 KB buffer, and put back by the stock's own Duplicate of a pattern
    (0x080479AC(object, source, pattern), through its chain: modmx's bytes, xlanes' wrap, which leaves a source that is no pattern alone): the
    steps, the 12 automation lanes, the pattern's settings (ours too), the stores and the views.  Both presses are swallowed.
  * Elsewhere (Patterns, Mixer, FX, Setup, ...) Clear + Duplicate goes on as before (mutate: every list ends).
  * Refused (Save's LED red ~1.5 s): no file of the Rhythm's size in the loaded project's slot (a new project never saved), a read that
    fails, a save in flight or kept (savedefer).
  * Not restored: the extra automation lanes of that pattern (xlanes: they live in the pack's patch bank).
RAM: rhstate "patrest" (4 B of the first block): [0] the question = track + 1 | pattern << 4, [1] a refusal shown, [2..3] its time (the HAL
tick >> 8).  The LED head has ledslim's shape (push, mov r4, r1, the chain, then its work) and is installed before it (build_rh99).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from thumb import (Asm, add_sp_imm, adds_imm8, adds_reg, b, b_cond, b_w, bl, cmp_imm, cmp_reg, h, ldr_imm, ldrb_imm, ldrh_imm,  # noqa: E402
                   lsls_imm, lsrs_imm, mov_reg, movs_imm, movt, movw, muls, orrs_reg, pop_list, push_list, raw, str_imm, strb_imm, strh_imm,
                   sub_sp_imm, subs_reg)
import countin as CI  # noqa: E402
import modmx as MX  # noqa: E402
import rhstate  # noqa: E402

ID_DUP, BIT_CLEAR = 24, 23
CTRL, O_HELD = CI.CTRL, 0xA0
POBJ, PSTRIDE, O_EDIT = 0x2003D508, 0x66C, 0x28     # the 8 tracks' pattern objects (vtable 0x080696A0): [+ 0x28] p0 = the pattern edited
PAT0, TRK_SZ, PAT_SZ = 0x2E4, 0x5140, 0xA28          # a pattern in the session record = in the project's file
STORE, P_PACK, P_LOADED = 0x20012478, 0, 11          # the loaded pack / project
SIZE, READ = 0x08045FCE, 0x08046054
BUF_LOCK, BUF_UNLOCK, BUF, LOCK_OWNER = 0x0802EF6A, 0x0802EF98, 0x20003F94, 5
KIND_SESS, FILE_SIZE = 2, 0x29484
MGR, O_BUSY, BUSY = 0x20042FF4, 0x48, 2
LIFE, FAILT = 20, 6                                  # the question ~5 s, a refusal ~1.5 s (units of 256 ms)
LED_DUP, LED_SAVE, COL_ASK, COL_NO = 56, 57, 0x01, 0x53
O = rhstate.OFF["patrest"][0]
S_ASK, S_FAIL, S_T = 0, 1, 2
INV = {"eq": "ne", "ne": "eq", "lo": "hs", "hs": "lo", "mi": "pl", "pl": "mi"}
assert PAT_SZ <= 0x1000


def popw(regs, lr=False): return h(0xE8BD) + h(sum(1 << r for r in regs) | (1 << 14 if lr else 0))


def arm_code(base, L, prev):
    a = Asm(base)
    E = a.emit
    zc = [0]

    def bc(target, cond):
        zc[0] += 1
        n = f"_r{zc[0]}"
        E(b_cond, n, INV[cond])
        E(b, target)
        a.label(n)

    def imm32(rd, v):
        E(movw, rd, v & 0xFFFF)
        E(movt, rd, (v >> 16) & 0xFFFF)

    def newest(idx):                                                       # r0 = the byte of parameter idx of the store in r0
        E(movs_imm, 1, idx)
        E(bl, CI.PARAM_NEW)
        E(ldrb_imm, 0, 0, 0)

    # ---- c_ptnow() -> r0 = (ms >> 8) & 0xFFFF
    a.label("c_ptnow")
    imm32(0, CI.HAL_TICK)
    E(ldr_imm, 0, 0, 0)
    E(lsrs_imm, 0, 0, 8)
    E(lsls_imm, 0, 0, 16)
    E(lsrs_imm, 0, 0, 16)
    E(raw, h(0x4770))

    # ---- c_ptst() -> r0 = our 4 bytes (0 before the stock is up or without our RAM); clobbers r1-r3
    a.label("c_ptst")
    E(push_list, [], lr=True)
    E(bl, L["c_ciok"])
    E(cmp_imm, 0, 0)
    E(b_cond, "ps_x", "eq")
    E(bl, L["c_rst"])
    E(cmp_imm, 0, 0)
    E(b_cond, "ps_x", "eq")
    E(adds_imm8, 0, O)
    a.label("ps_x")
    E(pop_list, [], pc=True)

    # ---- c_ptbtn (the button press's entry: r0 = ctrl, r1 = id): Clear + Duplicate in a track view = ask, then the pattern from the card
    a.label("c_ptbtn")
    E(cmp_imm, 1, ID_DUP)
    E(b_cond, "pb_go", "eq")
    E(b_w, prev["btn"])
    a.label("pb_go")
    E(push_list, [0, 1, 2, 4, 5, 6, 7], lr=True)
    imm32(0, CTRL + O_HELD)
    E(ldr_imm, 0, 0, 0)
    E(lsls_imm, 0, 0, 31 - BIT_CLEAR)
    bc("pb_p", "pl")                                                       # Clear not held
    E(bl, L["c_cishift"])
    E(cmp_imm, 0, 0)
    bc("pb_p", "ne")
    E(bl, "c_ptst")
    E(mov_reg, 7, 0)
    E(cmp_imm, 7, 0)
    bc("pb_p", "eq")
    E(bl, L["c_spview"])
    E(mov_reg, 5, 0)                                                       # r5 = the track
    E(cmp_imm, 5, 8)
    bc("pb_p", "hs")                                                       # not a track's views
    imm32(4, PSTRIDE)
    E(muls, 4, 5)
    imm32(0, POBJ)
    E(adds_reg, 4, 4, 0)                                                   # r4 = its pattern object
    E(ldr_imm, 0, 4, O_EDIT)
    newest(0)
    E(mov_reg, 6, 0)                                                       # r6 = the pattern edited
    E(cmp_imm, 6, 8)
    bc("pb_p", "hs")
    E(lsls_imm, 2, 6, 4)
    E(adds_reg, 2, 2, 5)
    E(adds_imm8, 2, 1)                                                     # r2 = the question's key
    E(bl, "c_ptnow")                                                       # (r0; r2 kept: it only uses r0)
    E(ldrb_imm, 1, 7, S_ASK)
    E(cmp_reg, 1, 2)
    E(b_cond, "pb_a", "ne")
    E(ldrh_imm, 1, 7, S_T)
    E(subs_reg, 1, 0, 1)
    E(lsls_imm, 1, 1, 16)
    E(lsrs_imm, 1, 1, 16)
    E(cmp_imm, 1, LIFE)
    E(b_cond, "pb_a", "hs")
    E(movs_imm, 1, 0)                                                      # confirmed
    E(strb_imm, 1, 7, S_ASK)
    E(bl, "c_ptdo")
    E(cmp_imm, 0, 0)
    E(b_cond, "pb_x", "eq")
    E(movs_imm, 0, 1)                                                      # refused: Save red
    E(strb_imm, 0, 7, S_FAIL)
    E(bl, "c_ptnow")
    E(strh_imm, 0, 7, S_T)
    E(b, "pb_x")
    a.label("pb_a")                                                        # asked (again)
    E(strb_imm, 2, 7, S_ASK)
    E(strh_imm, 0, 7, S_T)
    E(movs_imm, 1, 0)
    E(strb_imm, 1, 7, S_FAIL)
    a.label("pb_x")
    E(pop_list, [0, 1, 2, 4, 5, 6, 7], pc=True)                            # swallowed
    a.label("pb_p")
    E(raw, popw([0, 1, 2, 4, 5, 6, 7], lr=True))
    E(b_w, prev["btn"])

    # ---- c_ptdo(r4 = the pattern object, r5 = track, r6 = pattern) -> r0 = 0 done, 1 refused.  Frame r7 = sp (32 B): [0] cb 0 [4] ctx 0
    #      [8] &done [12] done [16] kind [20] the project's slot [24] its pack [28] spare
    a.label("c_ptdo")
    E(push_list, [4, 5, 6, 7], lr=True)
    E(sub_sp_imm, 32)
    E(mov_reg, 7, 13)
    if L.get("c_sdram"):                                                   # a save kept until the transport stops (savedefer)
        E(bl, L["c_sdram"])
        E(cmp_imm, 0, 0)
        E(b_cond, "do_m", "eq")
        E(ldrb_imm, 0, 0, 0)
        E(cmp_imm, 0, 0)
        bc("do_f", "ne")
        a.label("do_m")
    imm32(0, MGR)
    E(ldr_imm, 0, 0, O_BUSY)
    newest(1)
    E(cmp_imm, 0, BUSY)
    bc("do_f", "eq")                                                       # a save in flight
    E(movs_imm, 0, 0)
    for o in range(0, 32, 4):
        E(str_imm, 0, 7, o)
    E(mov_reg, 0, 7)
    E(adds_imm8, 0, 12)
    E(str_imm, 0, 7, 8)                                                    # &done
    E(movs_imm, 0, KIND_SESS)
    E(str_imm, 0, 7, 16)
    imm32(0, STORE)
    newest(P_LOADED)
    E(str_imm, 0, 7, 20)
    imm32(0, STORE)
    newest(P_PACK)
    E(str_imm, 0, 7, 24)
    E(mov_reg, 0, 7)
    E(adds_imm8, 0, 16)
    E(bl, SIZE)
    imm32(1, FILE_SIZE)
    E(cmp_reg, 0, 1)
    bc("do_f", "ne")                                                       # no file there: a project never saved
    E(movs_imm, 0, LOCK_OWNER)
    E(bl, BUF_LOCK)
    imm32(1, TRK_SZ)
    E(muls, 1, 5)
    E(movw, 2, PAT_SZ)
    E(muls, 2, 6)
    E(adds_reg, 1, 1, 2)
    E(movw, 2, PAT0)
    E(adds_reg, 1, 1, 2)                                                   # r1 = the pattern's offset in the file
    E(mov_reg, 0, 7)
    E(adds_imm8, 0, 16)
    imm32(2, BUF)
    E(movw, 3, PAT_SZ)
    E(bl, READ)
    E(cmp_imm, 0, 0)
    E(b_cond, "do_u", "ne")
    E(mov_reg, 0, 4)
    imm32(1, BUF)
    E(mov_reg, 2, 6)
    E(bl, prev["dup"])                                                     # the stock's Duplicate of a pattern, through its chain
    E(bl, BUF_UNLOCK)
    E(movs_imm, 0, 0)
    E(b, "do_x")
    a.label("do_u")
    E(bl, BUF_UNLOCK)
    a.label("do_f")
    E(movs_imm, 0, 1)
    a.label("do_x")
    E(add_sp_imm, 32)
    E(pop_list, [4, 5, 6, 7], pc=True)

    # ---- c_ptled (the LED task's calls: ctrl, frame): the chain, then the question (Duplicate blinks white) and a refusal (Save red)
    a.label("c_ptled")
    E(push_list, [4, 5], lr=True)
    E(mov_reg, 4, 1)
    E(bl, prev["ledtask"])
    E(bl, "c_ptst")
    E(mov_reg, 5, 0)
    E(cmp_imm, 5, 0)
    E(b_cond, "pl_x", "eq")
    E(ldrb_imm, 0, 5, S_ASK)
    E(ldrb_imm, 1, 5, S_FAIL)
    E(orrs_reg, 0, 1)
    E(b_cond, "pl_x", "eq")                                                # nothing pending
    E(bl, "c_ptnow")
    E(ldrh_imm, 1, 5, S_T)
    E(subs_reg, 0, 0, 1)
    E(lsls_imm, 0, 0, 16)
    E(lsrs_imm, 2, 0, 16)                                                  # r2 = its age
    E(ldrb_imm, 0, 5, S_ASK)
    E(cmp_imm, 0, 0)
    E(b_cond, "pl_f", "eq")
    E(cmp_imm, 2, LIFE)
    E(b_cond, "pl_b", "lo")
    E(movs_imm, 0, 0)                                                      # the question expired
    E(strb_imm, 0, 5, S_ASK)
    E(b, "pl_x")
    a.label("pl_b")
    imm32(0, CI.HAL_TICK)
    E(ldr_imm, 0, 0, 0)
    E(lsls_imm, 0, 0, 24)
    E(lsrs_imm, 0, 0, 31)                                                  # (ms >> 7) & 1
    E(movs_imm, 1, COL_ASK)
    E(cmp_imm, 0, 0)
    E(b_cond, "pl_w", "eq")
    E(movs_imm, 1, 0)
    a.label("pl_w")
    E(movs_imm, 0, 2 * LED_DUP)
    E(raw, h(0x5221))                                                      # strh r1, [r4, r0]
    E(b, "pl_x")
    a.label("pl_f")                                                        # a refusal: Save red ~1.5 s
    E(cmp_imm, 2, FAILT)
    E(b_cond, "pl_r", "lo")
    E(movs_imm, 0, 0)
    E(strb_imm, 0, 5, S_FAIL)
    E(b, "pl_x")
    a.label("pl_r")
    E(movs_imm, 1, COL_NO)
    E(movs_imm, 0, 2 * LED_SAVE)
    E(raw, h(0x5221))                                                      # strh r1, [r4, r0]
    a.label("pl_x")
    E(pop_list, [4, 5], pc=True)
    return a.assemble()


def install(img, report, base_addr):
    """Append the code; heads of the button press's entry and of the LED task's calls (before ledslim, which flattens the LED head)."""
    import rhbuild
    BASE = rhbuild.BASE
    assert "ledslim" not in report, "patrest: its LED head goes in before ledslim"
    lab = lambda m, k: int(report[m]["labels"][k], 16)                     # noqa: E731
    L = dict(c_ciok=lab("countin", "c_ciok"), c_cishift=lab("countin", "c_cishift"), c_rst=lab("rhstate", "c_rst"),
             c_spview=lab("stockplus", "c_spview"))
    if "savedefer" in report:
        L["c_sdram"] = lab("savedefer", "c_sdram")
    prev = dict(btn=rhbuild.bw_target(img, CI.BTN_ENTRY), ledtask=rhbuild.bl_target(img, CI.LED_CALLS[0]),
                dup=rhbuild.bl_target(img, MX.DUP_CALL))
    assert all(rhbuild.bl_target(img, c) == prev["ledtask"] for c in CI.LED_CALLS)
    code, labels = arm_code(base_addr, L, prev)
    img += bytes([0xFF]) * (base_addr - BASE - len(img)) + code
    while len(img) % 4:
        img += bytes([0xFF])
    rhbuild.patch(img, CI.BTN_ENTRY, f"b.w #{prev['btn']:#x}", b_w(CI.BTN_ENTRY, labels["c_ptbtn"]))
    for c in CI.LED_CALLS:
        rhbuild.patch(img, c, f"bl #{prev['ledtask']:#x}", bl(c, labels["c_ptled"]))
    report["patrest"] = dict(prev={k: hex(v) for k, v in prev.items()}, prev_led=hex(prev["ledtask"]),
                             labels={k: hex(v) for k, v in labels.items() if k.startswith("c_")})
    return labels, code
