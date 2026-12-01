"""The arpeggiator's hits between two micro steps, at their own millisecond (MIT; RH109; CIRCUIT-HACKS' arp.use_timed / use_tmfix of Betas 5.61 /
5.62 for the Circuit Rhythm 5706's drumarp).

drumarp plays while the transport runs on the track's grid of micro steps (the players' slot 2; a step has 6): a hit was due only when the
position was a whole number of the arpeggio's intervals.  A rate whose interval is not a whole number of micro steps (the track at 1/8 = 2
ticks a micro step, the arpeggio at 1/32 = 3 ticks) only met the grid every second or third hit: it played at half its rate (1/16) or less.

Now (drumarp OPT arptime): at a micro step that is not a hit, if the next hit falls before the next micro step, its time is kept (rhstate
"arptime": the HAL tick it is due at, 16 bits, and a pending flag; the interval in ms from the tempo, c_daint) and this module's head of the
Main task's loop (0x0802586C, the call of its timer service: the same task as the sequencer, the DSP service's lock not taken there; in
front of the black box's head) plays it with drumarp's own c_dafire once that ms is reached.  If the loop is late by a whole micro step, the
next micro step plays it first.  Stopped, or the arpeggio over = dropped.  Hits that fall on micro steps sound at the same time as before.
Not recorded (a hit between micro steps has no place in the pattern).

Limits and guards (the review of 2026-11-22):
  * only the track rates whose six micro steps are evenly spaced (1/16, 1/8, 1/4: 6, 12, 24 ticks a step): the stock calls the others' on whole
    ticks of 24 ppqn, unevenly (its table 0x0806651C: 1/8T at ticks 0, 2, 3, 4, 6, 7), so a hit timed from the nominal place came out swung;
    there the arpeggio plays as before (only the hits that meet the grid).  With those rates a step is always a whole number of intervals
    whenever a hit is timed, so no extra hit at the pattern's loop;
  * the interval at the clock's tempo: drumarp's c_datint stub is pointed at c_atint here, the same sum as c_daint with fixedrec's c_frbpm
    (the measured tempo when slaved to an external MIDI clock; the project's BPM otherwise);
  * just after a single press (F_FRESH) a timed hit within half an interval of the stock's own hit is dropped, as the grid path does;
  * a pending hit is dropped when an arpeggio starts or ends (drumarp's c_datclr), at once when the transport stops (c_atmain), and when the
    sequencer starts or continues (its vtables 0x08066B38 / the second base's thunks at 0x08066B80: start 0x08033D32, continue 0x08033E06 ->
    c_atst / c_atco; Play, MIDI Start /
    Continue): a hit left pending across a quick Stop / Play was played with the downbeat (the review of 2026-11-21);
  * a grid hit at this micro step leaves F_FRESH to the grid's own guard (the timed hit is a whole interval after it); the press time comes
    from S_NEXT with the interval c_da1st used (the project's tempo), the threshold from the clock's;
  * a hit played here gets one tick more of gate (rhstate "arptime" + 3 during the call, read by c_dahit): it lands just before the tick that
    counts the gates down, so it would otherwise be one tick shorter than a grid hit.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from thumb import (Asm, adds_imm8, b, b_cond, b_w, bl, cmp_imm, h, ldr_imm, ldrb_imm, ldrh_imm, lsls_imm, mov_reg, movs_imm, muls, pop_list, push_list,  # noqa: E402
                   movt, movw, raw, strb_imm, subs_reg)
import countin as CI  # noqa: E402
import drumarp as DA  # noqa: E402

TEMPO = 0x20012788

SVC_SITE = 0x0802586C
SEQ_VT_START, SEQ_START = 0x08066B44, 0x08033D32           # the sequencer's vtable: start(seq, source: 1 Play, 0 MIDI Start)
SEQ_VT_CONT, SEQ_CONT = 0x08066B48, 0x08033E06             # continue (stopped Shift + Play, MIDI Continue)
SEQ_VT2_START, SEQ_VT2_CONT = 0x08066B80, 0x08066B84       # the same two through the second base's thunks (0x08033D30 / 0x08033E04: subs r0,
                                                           #   #12, then the function): the transport's deferred call (0x08069734) uses these
INV = {"eq": "ne", "ne": "eq", "mi": "pl", "pl": "mi"}


def pushw(regs, lr=False): return h(0xE92D) + h(sum(1 << r for r in regs) | (1 << 14 if lr else 0))
def popw(regs, lr=False): return h(0xE8BD) + h(sum(1 << r for r in regs) | (1 << 14 if lr else 0))


def arm_code(base, L, prev):
    a = Asm(base)
    E = a.emit
    zc = [0]

    def bc(target, cond):
        zc[0] += 1
        n = f"_t{zc[0]}"
        E(b_cond, n, INV[cond])
        E(b, target)
        a.label(n)

    def imm32(rd, v):
        E(movw, rd, v & 0xFFFF)
        E(movt, rd, (v >> 16) & 0xFFFF)

    # ---- c_atmain (the Main task's loop, in front of its timer service): a pending hit whose ms has come
    a.label("c_atmain")
    E(raw, pushw([0, 1, 2, 3, 4, 5], lr=True))
    E(bl, L["c_ciok"])
    E(cmp_imm, 0, 0)
    bc("am_x", "eq")
    E(bl, L["c_rst"])
    E(cmp_imm, 0, 0)
    bc("am_x", "eq")
    E(adds_imm8, 0, DA.TM_O)
    E(mov_reg, 4, 0)
    E(ldrb_imm, 0, 4, 2)
    E(cmp_imm, 0, 0)
    bc("am_x", "eq")
    imm32(0, CI.TRANSPORT)
    E(movs_imm, 1, 0)
    E(bl, L["c_cinew"])
    E(cmp_imm, 0, 0)
    E(b_cond, "am_t", "ne")
    E(strb_imm, 0, 4, 2)                                                   # stopped: dropped at once (the LED task plays a stopped arpeggio)
    E(b, "am_x")
    a.label("am_t")
    imm32(0, CI.HAL_TICK)
    E(ldr_imm, 0, 0, 0)
    E(ldrh_imm, 1, 4, 0)
    E(subs_reg, 0, 0, 1)
    E(lsls_imm, 0, 0, 16)
    bc("am_x", "mi")                                                       # not yet (a signed 16-bit difference)
    E(movs_imm, 0, 0)
    E(strb_imm, 0, 4, 2)
    E(bl, L["c_dast"])
    E(mov_reg, 5, 0)
    E(cmp_imm, 5, 0)
    bc("am_x", "eq")
    E(ldrb_imm, 0, 5, DA.S_FL)
    E(lsls_imm, 0, 0, 31)
    bc("am_x", "pl")                                                       # the arpeggio is over
    E(movs_imm, 0, 1)                                                      # one tick more of gate (c_dahit reads it)
    E(strb_imm, 0, 4, 3)
    E(mov_reg, 0, 5)
    E(bl, L["c_dafire"])
    E(movs_imm, 0, 0)
    E(strb_imm, 0, 4, 3)
    a.label("am_x")
    E(raw, popw([0, 1, 2, 3, 4, 5], lr=True))
    E(b_w, prev)

    # ---- c_atst / c_atco: the sequencer's start / continue (its vtable; Play, MIDI Start / Continue): a hit still pending from before the
    #      stop is dropped (else the first micro step's late path played it with the downbeat)
    for nm, fn in (("c_atst", SEQ_START), ("c_atco", SEQ_CONT)):
        a.label(nm + "0")                                                  # the second base's thunk (its vtable 0x08066B80: subs r0, #12 first)
        E(raw, h(0x380C))
        a.label(nm)
        E(push_list, [4], lr=True)
        E(bl, L["c_datclr"])                                               # (r0-r3 kept)
        E(raw, popw([4], lr=True))
        E(b_w, fn)

    # ---- c_atint(r0 = track) -> the arpeggio's interval in ms at the clock's tempo (drumarp's c_daint with fixedrec's c_frbpm); clobbers r1-r3
    a.label("c_atint")
    E(push_list, [4], lr=True)
    E(bl, L["c_dati"])
    E(mov_reg, 4, 0)
    imm32(0, TEMPO)
    E(movs_imm, 1, 0)
    E(bl, L["c_frbpm"])
    E(ldrb_imm, 1, 0, 0)
    E(cmp_imm, 1, 30)
    E(b_cond, "ai_b", "hs")
    E(movs_imm, 1, 120)
    a.label("ai_b")
    imm32(0, 2500)
    E(muls, 0, 4)
    E(raw, DA.udiv(0, 0, 1))
    E(pop_list, [4], pc=True)
    return a.assemble()


def install(img, report, base_addr):
    import rhbuild
    from thumb import bl as bl_enc
    BASE = rhbuild.BASE
    assert rhbuild.OPT.get("arptime") and "resmap" not in report
    lab = lambda m, k: int(report[m]["labels"][k], 16)                     # noqa: E731
    L = dict(c_ciok=lab("countin", "c_ciok"), c_cinew=lab("countin", "c_cinew"), c_rst=lab("rhstate", "c_rst"),
             c_dast=lab("drumarp", "c_dast"), c_dafire=lab("drumarp", "c_dafire"), c_dati=lab("drumarp", "c_dati"),
             c_frbpm=lab("fixedrec", "c_frbpm"), c_datclr=lab("drumarp", "c_datclr"))
    assert DA.BPM0 if hasattr(DA, "BPM0") else True
    prev = rhbuild.bl_target(img, SVC_SITE)
    code, labels = arm_code(base_addr, L, prev)
    img += bytes([0xFF]) * (base_addr - BASE - len(img)) + code
    while len(img) % 4:
        img += bytes([0xFF])
    rhbuild.patch(img, SVC_SITE, f"bl #{prev:#x}", bl_enc(SVC_SITE, labels["c_atmain"]))
    stub, daint = lab("drumarp", "c_datint"), lab("drumarp", "c_daint")
    rhbuild.patch(img, stub, f"b.w #{daint:#x}", b_w(stub, labels["c_atint"]))
    rhbuild.patch_word(img, SEQ_VT_START, SEQ_START | 1, labels["c_atst"] | 1)
    rhbuild.patch_word(img, SEQ_VT_CONT, SEQ_CONT | 1, labels["c_atco"] | 1)
    rhbuild.patch_word(img, SEQ_VT2_START, (SEQ_START - 2) | 1, labels["c_atst0"] | 1)
    rhbuild.patch_word(img, SEQ_VT2_CONT, (SEQ_CONT - 2) | 1, labels["c_atco0"] | 1)
    report["arptime"] = dict(prev=hex(prev), labels={k: hex(v) for k, v in labels.items() if k.startswith("c_")})
    return labels, code
