"""The metronome's click only on the cue side (MIT; RH130; CIRCUIT-HACKS' cueclk of SC48.1 / Beta 3.38, docs/PENDIENTES_HACKS.md n.º 9:
«metronome on Cue listen only (when metronome and Cue listen are enabled)»), ours, for the Circuit Rhythm 5706.

The stock of the Rhythm (read in its image and its core 0 program, run in dsptool):
  * the beat listener 0x080333AA -> 0x08046780(0xFF, 0, 0x60) -> 0x08040874 -> 0x08030D72: the metronome's level (0x08046410(0x21, 9)) to
    core 0 Y:$10E (0x08031200(0, level << 8, 0x810E)); countin / clkci's clicks are the same call;
  * core 0: the block function ends ($2B4) with r7 = the frame's start in the output ring (Y:$FFD; M7 = $3FF) and `jsr $1AC5`, the click: a
    parabola-sine burst started by Y:$10E, its state at X:$1C55.., added in a `dor n1` loop to the ring itself (after the master filter, the
    Grid FX and the compressor), the same sample on L and R:
        $1ADF  move #>$7fc000,x1
        $1AE9  move x:(r7)+,b b,y0 / mac y1,y0,b x:(r7)-,a / mac y1,y0,a (r5)+n5 / move b,x:(r7)+ / move a,x:(r7)+
    A track's pan cannot move it.  The Rhythm has no headphone bus: Remix's cue (RH47) is L = the main, R = the cue sends.

Ours (with Remix's cue mode on, the click on R only; off = the stock word for word):
  * core 0: $1ADF -> `jsr CC`; the body with two pointers, the same five words: `move x:(r6),b b,y0 / mac y1,y0,b x:(r7),a /
    mac y1,y0,a (r5)+n5 / move b,x:(r6)+n6 / move a,x:(r7)+n7`; CC (P:$2-$8, the unused stack error / illegal / debug / trap vectors, and
    P:$38-$3C, the unused ESAI transmit vectors; the NMI's $A / $B left as the stock's nops, as rhdsp1's landing does on core 1): the stock's x1, n6 = n7 = 2, r6 = the frame's L, r7 = its R, and with X:FLAG != 0
    r6 = R too (`tne`): both halves read R, add the click and write R (the same value twice); L is not touched.  r6 / n6 / n7 are reloaded by
    the stock before their next use (the main loop, the block function); M6 is linear (set at boot) and a block's 64 words never cross the
    ring's end (Y:$FFD starts at 0, cleared at boot, and moves by 2 x X:$3A);
  * X:FLAG = X:$5189 (between drybus's DKEY $5188 and MT $518A; cleared by the stock's start-up = the stock);
  * the ARM (cue OPT cueclk, in cue's LED head after c_curam): with c_ciok and cthresh READY, X:FLAG = the cue mode on (1) / off (0) when it
    changes and every REFRESH frames (one SPI write; a core 0 reload clears it); rhstate OFF "cueclk" = 0x80 | the flag sent | the frames
    to the refresh << 1.
Cost: core 0 + 9 words when a click sounds; 12 words of P (vectors), 1 word of X; the ARM ≈ 80 B.
"""
from __future__ import annotations

FLAG = 0x5189
CC_AT, CC2_AT = 0x2, 0x38
AT_X1, AT_BODY = 0x1ADF, 0x1AE9
STOCK_X1 = [0x45F400, 0x7FC000]                                     # move #>$7fc000,x1
STOCK_BODY = [0x1E9F00, 0x56D7BA, 0x204DB2, 0x575F00, 0x565F00]
BODY1 = 0x1EA600                                                   # move x:(r6),b b,y0 (dsptool's asm drops the b,y0: the word by hand)
BODY = ["mac y1,y0,b x:(r7),a", "mac y1,y0,a (r5)+n5", "move b,x:(r6)+n6", "move a,x:(r7)+n7"]
REFRESH = 63                                                        # frames (6 bits)
DSP_W = 0x08031200                                                  # (core, value << 8, 16-bit host address)


def on():
    import rhbuild
    return bool(rhbuild.OPT.get("cueclk"))


def pieces():
    """-> [(at, words)]: CC in the vectors, the two in-place hooks"""
    import core0 as C0
    import rhdsppatch as DP
    cc = ["move #>$7fc000,x1", "move #2,n7", "move #2,n6", "move r7,r6", "move (r7)+", ("bra", CC2_AT)]
    cc2 = [f"move x:>${FLAG:x},b", "tst b", "tne x0,a r7,r6", "rts"]
    w1, _ = C0.asm_at(cc, CC_AT)
    w2, _ = C0.asm_at(cc2, CC2_AT)
    assert len(w1) <= 7 and len(w2) <= 6, (len(w1), len(w2))                # P:$2-$8 and $38-$3D: the NMI's $A / $B stay the stock's nops
    body = [BODY1] + DP.asm(BODY)
    assert len(body) == len(STOCK_BODY), body
    return [(CC_AT, w1), (CC2_AT, w2), (AT_X1, list(DP.jsr(CC_AT))), (AT_BODY, body)]


def segs():
    """core 0's segments, the stock's words at the two hooks checked"""
    import core0 as C0
    import rhbuild
    _, _, ws = C0.block_words(rhbuild.load_stock())
    assert ws[AT_X1:AT_X1 + 2] == STOCK_X1, [hex(x) for x in ws[AT_X1:AT_X1 + 2]]
    assert ws[AT_BODY:AT_BODY + 5] == STOCK_BODY, [hex(x) for x in ws[AT_BODY:AT_BODY + 5]]
    out = pieces()
    assert len(out[2][1]) == 2, out[2]
    return out


def arm_part(E, a, L, ram_reg=4, mode_reg=0):
    """cue's LED head, right after c_curam (r0 = the RAM when the mode is on, else 0; r1 = the RAM, != 0): X:FLAG kept = the mode.
    Clobbers r0-r3; uses r6 as scratch (c_culed sets it again after)."""
    import rhstate
    from thumb import b, b_cond, bl, cmp_imm, movs_imm, movt, movw, ldrb_w, strb_w, lsls_imm, orrs_reg, subs_imm8, ands_reg, cmp_reg
    import cthresh as CT
    o = rhstate.OFF["cueclk"][0]
    E(movs_imm, 6, 0)
    E(cmp_imm, mode_reg, 0)
    E(b_cond, "cc_f", "eq")
    E(movs_imm, 6, 1)                                                     # r6 = the flag
    a.label("cc_f")
    E(bl, L["c_rst"])
    E(cmp_imm, 0, 0)
    E(b_cond, "cc_x", "eq")
    E(ldrb_w, 1, 0, CT.O_ST + 1)
    E(cmp_imm, 1, CT.READY)
    E(b_cond, "cc_x", "ne")                                               # core 0 not ours yet
    E(ldrb_w, 1, 0, o)
    E(movs_imm, 2, 0x81)
    E(ands_reg, 2, 1)
    E(movs_imm, 3, 0x80)
    E(orrs_reg, 3, 6)
    E(cmp_reg, 2, 3)
    E(b_cond, "cc_s", "ne")                                               # not sent yet, or another flag
    E(movs_imm, 2, 0x7E)
    E(ands_reg, 2, 1)
    E(b_cond, "cc_s", "eq")                                               # the refresh is due
    E(subs_imm8, 1, 2)
    E(strb_w, 1, 0, o)
    E(b, "cc_x")
    a.label("cc_s")
    E(movs_imm, 1, 0x80 | REFRESH << 1)
    E(orrs_reg, 1, 6)
    E(strb_w, 1, 0, o)
    E(movs_imm, 0, 0)
    E(lsls_imm, 1, 6, 8)
    E(movw, 2, FLAG)
    E(bl, DSP_W)
    a.label("cc_x")
