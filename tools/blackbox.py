"""Black box for the Circuit Rhythm 5706 (MIT; RH106; CIRCUIT-HACKS' tools/blackbox.py of SC56.6 / SC56.8 / Alpha 7.01 / 7.15 for the Rhythm,
our code; the user, 2026-11-20: «Both» = commit RH105 and build the black box).

What it is for: a panel that stops answering while the sound goes on, a crash, a lock-up, an unexplained restart (RD46's cache hang, the A0.09
boot loop).  The device keeps a record of what happened last, survives the restart that follows, and the app reads it over USB.

  * The record: the last 1 KB of the backup SRAM (BB = 0x40024C00; xlanes OPT bbkeep keeps its lanes below it).  The backup SRAM keeps its
    content across a reset (not across a power-off: no battery), the stock never names it since noes (RH97), the bootloader has no literal of
    it.  Signed "BBX1" + FMT; a record that is not signed at boot (a cold power-on: noise) is zeroed and signed.  It is not ordinary RAM, so
    rhstate's raminit does not touch it (CLAUDE.md, the RAM rule: the live fields are written at boot before any read).
  * The reset cause comes from the record, not from RCC_CSR (the bootloader reads it and clears it with RMVF before the app runs: always 0 here,
    kept raw in case the device says otherwise).  At boot (0x08025E0E, the stock's reset-cause read, before interrupts are on), a signed record:
      - F_INTENT (we restarted the unit: SYSRESETREQ after a capture) -> the capture gets ST_RESET;
      - F_PLANNED (the stock's own system reset 0x08043696, the firmware update request) -> nothing (an install);
      - neither -> an unknown restart (the hardware watchdog, a lock-up): a capture of ours waiting gets ST_RESET; with nothing frozen the
        breadcrumbs as they were are frozen as ST_WARM.
  * Breadcrumbs (nothing frozen): every pad (press / release), button (down / up) and knob (its repeats fold) through the controller's input
    thunks 0x080295CA / D8 / FC -> a ring of 16 x (ms, kind, id, the view & 0xFFFF), the input's task and SP; the LED task's frames (a head
    in front of the chain, flattened by ledslim: its pre work stores the frame's start, task and SP, its post work the end and the count).
  * Watchdog in the main loop (0x0802586C, the Main task's timer service, every pass): its heartbeat; playing since before the last LED frame
    and no frame for STALL_MS = a UI hang: frozen (the controller, the LED task's TCB and saved stack), the LED task's saved PC / LR sampled 8
    times 50 ms apart, then the unit restarts (F_INTENT, SYSRESETREQ).
  * SysTick (every ms, before the stock's): the main loop not run for STALL2_MS = a stall, frozen with the interrupted frame and the running
    task's PC / LR every 50 ms; a stall that ends (the main loop runs again) is dropped (card work the main loop waits for).  Playing, a
    stall of DEAD_MS, or of DEAD2_MS with no LED frame for DEAD2_MS either = the unit looks dead: restart (the record survives; USB is
    answered by the main loop, so a dead main loop can only be read after a restart).
  * Faults (vectors 3-6): the first one captured (the exception frame, CFSR / HFSR / MMFAR or BFAR, the vector, EXC_RETURN, the running task's
    TCB and stack, the main loop's stack), then the unit restarts at once (the stock's handlers spin until the 8 s watchdog).
  * Save (LED 57) blinks red (0x55, errled's rhythm: 256 ms on / off) while a record waits to be read: frozen, not a hand capture, not a stall
    still in course.  The app's Clear ends it (or a power-off, which loses the record).
  * USB (SysEx, in front of fwid; exact lengths: rdiag's requests are always 232 B):
      F0 7D 43 54 01 seq c 00 + 128 x 00 + F7 (137 B) -> F0 7D 43 54 41 seq c ok + the 64 bytes of chunk c (0..15) as 128 nibbles + F7
      F0 7D 43 54 02 seq + 7 x 00 + F7 (14 B) = clear (-> 42 seq 01 ..);  03 = capture now (no restart, -> 43 seq state);
      04 = capture now and restart ~250 ms later (the test that the record survives a reset; -> 44 seq state).
    The same bytes as Hacks for 01-03 (one app code); the record's layout is this file's OFF (FMT 0x82: the app tells it from Hacks' 1 / 2).
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from thumb import (Asm, adds_imm8, adds_reg, ands_reg, b, b_cond, b_w, bl, cmp_imm, cmp_reg, h, ldr_imm, ldrb_imm, lsls_imm,  # noqa: E402
                   lsrs_imm, mov_reg, movs_imm, movt, movw, muls, orrs_reg, pop_list, push_list, raw, str_imm, strb_imm, strh_imm,
                   subs_reg, subs_imm8, tst_reg)
import countin as CI  # noqa: E402
import rdiag as RD  # noqa: E402

BB, SIZE, BKP = 0x40024C00, 0x400, 0x40024000
SIG = 0x31584242                                              # "BBX1"
FMT = 0x82                                                    # Remix's layout (Hacks: 1 / 2)
HAL_TICK, CUR_TCB, CTRL, VIEW = 0x20006F3C, 0x20006550, 0x200487C8, 0x7C
TRANSPORT = CI.TRANSPORT
RCC_AHB1ENR, BKPSRAMEN = 0x40023830, 1 << 18
RCC_APB1ENR, PWREN = 0x40023840, 1 << 28
PWR_CR1, DBP = 0x40007000, 1 << 8
RCC_CSR = 0x40023874
AIRCR, RESET_KEY = 0xE000ED0C, 0x05FA0004
SCB_CFSR = 0xE000ED28                                         # + 4 HFSR, + 12 MMFAR, + 16 BFAR
RAM_LO, RAM_HI = 0x20000000, 0x20050000

CSR_SITE, CSR_FN = 0x08025E0E, 0x0802A888                    # main(): the stock's reset-cause read, before interrupts are on
SVC_SITE, SVC_FN = 0x0802586C, 0x0802677A                    # the Main task's loop: its timer service
PLAN_SITE = 0x08043696                                        # the stock's system reset (dsb; AIRCR = SYSRESETREQ; b .)
ENTRIES = ((0x080295CA, "pad", 0x08040108), (0x080295D8, "btn", 0x0804012A), (0x080295FC, "knob", 0x0804015E))
FAULT_VECS, SYSTICK_VEC = (3, 4, 5, 6), 15

STALL_MS, SAMPLE_MS, NSAMP = 15000, 50, 8                     # a UI hang (playing, no LED frame), the PC samples
STALL2_MS, DEAD_MS, DEAD2_MS = 1500, 30000, 6000              # a main-loop stall; the unit looks dead
REQ_TICKS = 250                                               # 04: the restart this many main-loop passes after the reply
LED_SAVE, COL_SHOW = 57, 0x55                                 # Save; red (errled's), not animated, not in 0xD2-0xE0

ST_FROZEN, ST_RESET, ST_MANUAL, ST_PLAY, ST_FAULT, ST_STALL, ST_WARM = 1, 2, 4, 8, 16, 32, 64
F_ARMED, F_INTENT, F_PLANNED, F_LED, F_REQ = 1, 2, 4, 8, 16
K_PRESS, K_RELEASE, K_PAD, K_PADUP, K_KNOB = 1, 2, 3, 4, 5

OFF = dict(sig=0, st=4, fmt=5, ns=6, ri=7, fl=8, req=9, stall=12, view=16, ltos=20, itos=24, lf0=28, lf1=32, lfn=36, lsp=40, ltcb=44, itcb=48,
           isp=52, play=56, boots=60, now=64, ft=68, itime=72, xtra=76, csr=80, cfsr=84, hfsr=88, fadr=92, rtcb=96, mtcb=100,
           gmain=104, gled=108, llive=112, rpc=116, rlr=120, fboot=124, pc=128, mgr1=192, mgr2=224, ring=256, tcb=384, stk1=480, stk2=848)
O = type("O", (), {k.upper(): v for k, v in OFF.items()})
N_RING, RING_E = 16, 8
MGR1, N_MGR1, MGR2, N_MGR2, N_TCB, N_STK1, N_STK2 = 0x70, 32, 0xA0, 32, 96, 368, 176
assert O.PC + 8 * NSAMP == O.MGR1 and O.MGR1 + N_MGR1 == O.MGR2 and O.MGR2 + N_MGR2 == O.RING and O.RING + N_RING * RING_E == O.TCB
assert O.TCB + N_TCB == O.STK1 and O.STK1 + N_STK1 == O.STK2 and O.STK2 + N_STK2 == SIZE
LIVE = (O.BOOTS, O.NOW, O.FL, O.MTCB, O.LLIVE)               # words the clear keeps (FL's word holds REQ)
assert O.FL % 4 == 0 and O.REQ == O.FL + 1 and O.REQ < 32
LEN_READ, LEN_CMD, CHUNK = 137, 14, 64
assert SIZE // CHUNK <= 16 and LEN_READ == 8 + 2 * CHUNK + 1 and LEN_CMD != RD.PAD and LEN_READ != RD.PAD

INV = {"eq": "ne", "ne": "eq", "lo": "hs", "hs": "lo", "hi": "ls", "ls": "hi", "mi": "pl", "pl": "mi"}


def W(rt, rn, imm, op): return h(op | rn) + h(rt << 12 | imm)
def ldr_w(rt, rn, imm): return W(rt, rn, imm, 0xF8D0)
def str_w(rt, rn, imm): return W(rt, rn, imm, 0xF8C0)
def ldrb_w(rt, rn, imm): return W(rt, rn, imm, 0xF890)
def strb_w(rt, rn, imm): return W(rt, rn, imm, 0xF880)
def pushw(regs, lr=False): return h(0xE92D) + h(sum(1 << r for r in regs) | (1 << 14 if lr else 0))
def popw(regs, lr=False): return h(0xE8BD) + h(sum(1 << r for r in regs) | (1 << 14 if lr else 0))
def mov_from_sp(rd): return h(0x4668 | rd)                   # mov rd, sp (rd < 8)
DSB = h(0xF3BF) + h(0x8F4F)
RET = h(0x4770)


def strh_reg(rt, rn, rm): return h(0x5200 | rm << 6 | rn << 3 | rt)
def str_reg(rt, rn, rm): return h(0x5000 | rm << 6 | rn << 3 | rt)
def ldr_reg(rt, rn, rm): return h(0x5800 | rm << 6 | rn << 3 | rt)
def ldrb_reg(rt, rn, rm): return h(0x5C00 | rm << 6 | rn << 3 | rt)


def arm_code(base, L):
    """L: the addresses this code calls or continues to (prev_led, sx_cont, router_ptr, c_ciok, c_cinew, vec3.., vec15)"""
    import rhbuild
    B2 = bool(rhbuild.OPT.get("bb2"))                         # (RH107) the review's fixes (see the module's end)
    a = Asm(base)
    E = a.emit
    zc = [0]

    def bc(target, cond):                                     # a conditional branch of any reach
        zc[0] += 1
        n = f"_b{zc[0]}"
        E(b_cond, n, INV[cond])
        E(b, target)
        a.label(n)

    def imm32(rd, v):
        E(movw, rd, v & 0xFFFF)
        E(movt, rd, (v >> 16) & 0xFFFF)

    def now(rd):
        imm32(rd, HAL_TICK)
        E(ldr_imm, rd, rd, 0)

    def addr_of(rd, off):                                     # rd = r4 + off (any offset)
        E(movw, rd, off)
        E(adds_reg, rd, rd, 4)

    # ---- c_bbok() -> r0 = BB if its clock is on and it is signed, else 0; clobbers r1, r12
    a.label("c_bbok")
    imm32(1, RCC_AHB1ENR); E(ldr_imm, 1, 1, 0); E(lsls_imm, 1, 1, 13); E(b_cond, "ok_0", "pl")
    imm32(0, BB); E(ldr_imm, 1, 0, 0); imm32(12, SIG); E(cmp_reg, 1, 12); E(b_cond, "ok_0", "ne")
    E(ldrb_imm, 1, 0, O.FMT); E(cmp_imm, 1, FMT); E(b_cond, "ok_x", "eq")
    a.label("ok_0"); E(movs_imm, 0, 0)
    a.label("ok_x"); E(cmp_imm, 0, 0); E(raw, RET)

    # ---- c_bbval(r0 = address, r1 = length) -> r0 = the address if [r0, r0 + r1) is RAM and r0 is word-aligned, else 0; clobbers r2
    a.label("c_bbval")
    E(lsls_imm, 2, 0, 30); E(b_cond, "vl_0", "ne")
    imm32(2, RAM_LO); E(cmp_reg, 0, 2); E(b_cond, "vl_0", "lo")
    E(adds_reg, 2, 0, 1); imm32(1, RAM_HI); E(cmp_reg, 2, 1); E(b_cond, "vl_0", "hi")
    E(raw, RET)
    a.label("vl_0"); E(movs_imm, 0, 0); E(raw, RET)

    # ---- c_bbcpy(r0 = dst, r1 = src, r2 = n, a multiple of 4): words; an invalid source = zeros; clobbers r0-r3
    a.label("c_bbcpy")
    E(push_list, [4, 5, 6], lr=True)
    E(mov_reg, 4, 0); E(mov_reg, 5, 1); E(mov_reg, 6, 2)
    E(mov_reg, 0, 5); E(movs_imm, 1, 4) if B2 else E(mov_reg, 1, 6); E(bl, "c_bbval"); E(mov_reg, 5, 0)
    if B2:
        imm32(12, RAM_HI - 4)
    E(movs_imm, 3, 0)
    a.label("cp_l"); E(cmp_reg, 3, 6); E(b_cond, "cp_x", "hs")
    E(movs_imm, 0, 0); E(cmp_imm, 5, 0); E(b_cond, "cp_w", "eq")
    if B2:
        E(adds_reg, 1, 5, 3); E(cmp_reg, 1, 12); E(b_cond, "cp_w", "hi")          # (r0 = 0 already)
    E(raw, ldr_reg(0, 5, 3))
    a.label("cp_w"); E(raw, str_reg(0, 4, 3)); E(adds_imm8, 3, 4); E(b, "cp_l")
    a.label("cp_x"); E(pop_list, [4, 5, 6], pc=True)

    # ---- c_bbtos(r0 = TCB) -> r0 = its saved stack pointer (pxTopOfStack) if the TCB and it are RAM, else 0; clobbers r1-r2
    a.label("c_bbtos")
    E(push_list, [], lr=True)
    E(movs_imm, 1, N_TCB); E(bl, "c_bbval"); E(cmp_imm, 0, 0); E(b_cond, "ts_x", "eq")
    E(ldr_imm, 0, 0, 0); E(movs_imm, 1, 0x80); E(bl, "c_bbval")
    a.label("ts_x"); E(pop_list, [], pc=True)

    # ---- c_bbsmp(r4 = BB): the LED task's saved PC / LR (pxTopOfStack: r4-r11, EXC_RETURN, s16-s31 when its bit 4 is 0, then the exception
    #      frame r0-r3, r12, LR, PC; the Rhythm's PendSV 0x08025C10) -> sample ns; ns + 1 (up to NSAMP); clobbers r0-r3
    a.label("c_bbsmp")
    E(push_list, [5], lr=True)
    E(ldrb_imm, 5, 4, O.NS); E(cmp_imm, 5, NSAMP); E(b_cond, "sm_x", "hs")
    E(ldr_imm, 0, 4, O.LTCB); E(bl, "c_bbtos"); E(movs_imm, 1, 0); E(movs_imm, 2, 0); E(cmp_imm, 0, 0); E(b_cond, "sm_w", "eq")
    E(ldr_imm, 3, 0, 32); E(adds_imm8, 0, 36); E(lsls_imm, 3, 3, 27); E(b_cond, "sm_f", "mi"); E(adds_imm8, 0, 64)
    a.label("sm_f"); E(movs_imm, 1, 32); E(bl, "c_bbval"); E(movs_imm, 1, 0); E(movs_imm, 2, 0); E(cmp_imm, 0, 0); E(b_cond, "sm_w", "eq")
    E(ldr_imm, 1, 0, 24); E(ldr_imm, 2, 0, 20)
    a.label("sm_w"); E(lsls_imm, 3, 5, 3); E(adds_reg, 3, 3, 4); E(raw, str_w(1, 3, O.PC)); E(raw, str_w(2, 3, O.PC + 4))
    E(adds_imm8, 5, 1); E(strb_imm, 5, 4, O.NS)
    a.label("sm_x"); E(pop_list, [5], pc=True)

    # ---- c_bbcom(r4 = BB, r5 = now): what every capture keeps: the time, the view, the controller, the boot; clobbers r0-r3
    a.label("c_bbcom")
    E(push_list, [], lr=True)
    E(str_imm, 5, 4, O.FT)
    imm32(1, CTRL); E(ldr_imm, 0, 1, VIEW); E(str_imm, 0, 4, O.VIEW)
    E(ldr_imm, 0, 4, O.BOOTS); E(str_imm, 0, 4, O.FBOOT)
    addr_of(0, O.MGR1); imm32(1, CTRL + MGR1); E(movs_imm, 2, N_MGR1); E(bl, "c_bbcpy")
    addr_of(0, O.MGR2); imm32(1, CTRL + MGR2); E(movs_imm, 2, N_MGR2); E(bl, "c_bbcpy")
    E(pop_list, [], pc=True)

    # ---- c_bbfrz(r0 = state; r4 = BB, r5 = now): a UI hang (the main loop): the LED task's TCB and stack, the input task's; clobbers r0-r3
    a.label("c_bbfrz")
    E(push_list, [6, 7], lr=True)
    E(strb_imm, 0, 4, O.ST)                                                              # first: the recorders stop
    E(ldr_imm, 0, 4, O.LF1); E(subs_reg, 0, 5, 0); E(str_imm, 0, 4, O.STALL)
    E(bl, "c_bbcom")
    addr_of(0, O.TCB); E(ldr_imm, 1, 4, O.LTCB); E(movs_imm, 2, N_TCB); E(bl, "c_bbcpy")
    E(ldr_imm, 0, 4, O.LTCB); E(bl, "c_bbtos"); E(mov_reg, 6, 0); E(str_imm, 6, 4, O.LTOS)
    addr_of(0, O.STK1); E(mov_reg, 1, 6); E(movw, 2, N_STK1); E(bl, "c_bbcpy")
    E(movs_imm, 7, 0); E(ldr_imm, 0, 4, O.ITCB); E(ldr_imm, 1, 4, O.LTCB); E(cmp_reg, 0, 1); E(b_cond, "fz_o", "ne")
    E(cmp_imm, 6, 0); E(b_cond, "fz_t", "eq"); E(movw, 7, N_STK1); E(adds_reg, 7, 7, 6); E(b, "fz_t")   # the same task: its stack goes on
    a.label("fz_o"); E(bl, "c_bbtos"); E(mov_reg, 7, 0)
    a.label("fz_t"); E(str_imm, 7, 4, O.ITOS)
    addr_of(0, O.STK2); E(mov_reg, 1, 7); E(movs_imm, 2, N_STK2); E(bl, "c_bbcpy")
    E(movs_imm, 0, 0); E(strb_imm, 0, 4, O.NS); E(bl, "c_bbsmp")
    E(pop_list, [6, 7], pc=True)

    # ---- c_bbrst(r4 = BB): our restart: F_INTENT, then SYSRESETREQ (the priority group kept)
    a.label("c_bbrst")
    E(ldrb_imm, 0, 4, O.FL); E(movs_imm, 1, F_INTENT); E(orrs_reg, 0, 1); E(strb_imm, 0, 4, O.FL)
    E(raw, DSB); imm32(0, AIRCR); E(ldr_imm, 1, 0, 0); E(movs_imm, 2, 7); E(lsls_imm, 2, 2, 8); E(ands_reg, 1, 2)
    imm32(2, RESET_KEY); E(orrs_reg, 1, 2); E(str_imm, 1, 0, 0); E(raw, DSB)
    a.label("rst_l"); E(b, "rst_l")

    # ---- c_bbcsr (main(), the reset-cause read: once a boot, interrupts off): the backup SRAM's clocks on (OR only), the record signed or
    #      classified, this boot's live words; then the stock's read
    a.label("c_bbcsr")
    E(push_list, [4, 5, 6], lr=True)
    for reg_, bit in ((RCC_APB1ENR, PWREN), (PWR_CR1, DBP), (RCC_AHB1ENR, BKPSRAMEN)):
        imm32(0, reg_); E(ldr_imm, 1, 0, 0); imm32(2, bit); E(orrs_reg, 1, 2); E(str_imm, 1, 0, 0); E(ldr_imm, 1, 0, 0)
    E(raw, DSB)
    imm32(4, BB); E(ldr_imm, 0, 4, 0); imm32(1, SIG); E(cmp_reg, 0, 1); E(b_cond, "cs_new", "ne")
    E(ldrb_imm, 0, 4, O.FMT); E(cmp_imm, 0, FMT); E(b_cond, "cs_cls", "eq")
    a.label("cs_new")                                                                     # not signed (a power-on): zeroed and signed
    E(movs_imm, 1, 0); E(movs_imm, 3, 0)
    a.label("cs_z"); E(raw, str_reg(1, 4, 3)); E(adds_imm8, 3, 4); E(movw, 2, SIZE); E(cmp_reg, 3, 2); E(b_cond, "cs_z", "lo")
    imm32(1, SIG); E(str_imm, 1, 4, 0); E(movs_imm, 1, FMT); E(strb_imm, 1, 4, O.FMT); E(b, "cs_live")
    a.label("cs_cls")
    E(ldrb_imm, 5, 4, O.ST); E(ldrb_imm, 6, 4, O.FL)
    E(lsls_imm, 0, 5, 31); E(b_cond, "cs_nf", "pl")                                      # frozen: a capture of ours waits
    E(movs_imm, 0, F_INTENT); E(tst_reg, 6, 0); E(b_cond, "cs_r", "ne")                   # we restarted the unit after it
    E(movs_imm, 0, ST_MANUAL); E(tst_reg, 5, 0); E(b_cond, "cs_live", "ne")              # a hand capture: a restart is not news
    a.label("cs_r"); E(movs_imm, 0, ST_RESET); E(orrs_reg, 5, 0); E(strb_imm, 5, 4, O.ST); E(b, "cs_live")
    a.label("cs_nf")
    E(movs_imm, 0, F_INTENT | F_PLANNED); E(tst_reg, 6, 0); E(b_cond, "cs_live", "ne")   # ours with nothing frozen, or an install
    E(movs_imm, 5, ST_FROZEN | ST_WARM | ST_RESET); E(strb_imm, 5, 4, O.ST)             # unknown: the breadcrumbs as they were
    E(ldr_imm, 0, 4, O.NOW); E(str_imm, 0, 4, O.FT); E(movs_imm, 0, 0); E(str_imm, 0, 4, O.STALL); E(strb_imm, 0, 4, O.NS)
    E(ldr_imm, 0, 4, O.BOOTS); E(str_imm, 0, 4, O.FBOOT)
    a.label("cs_live")                                                                    # this boot
    E(ldr_imm, 0, 4, O.BOOTS); E(adds_imm8, 0, 1); E(str_imm, 0, 4, O.BOOTS)
    imm32(1, RCC_CSR); E(ldr_imm, 0, 1, 0); E(str_imm, 0, 4, O.CSR)
    E(movs_imm, 0, 0); E(str_imm, 0, 4, O.NOW); E(str_imm, 0, 4, O.FL); E(str_imm, 0, 4, O.LLIVE)   # FL's word: flags, REQ
    E(ldrb_imm, 1, 4, O.ST); E(lsls_imm, 1, 1, 31); E(b_cond, "cs_x", "mi")
    for o in (O.LF0, O.LF1, O.LFN, O.PLAY, O.GMAIN, O.GLED):
        E(str_imm, 0, 4, o)
    if B2:
        E(strb_imm, 0, 4, O.RI); E(str_imm, 0, 4, O.ITIME)
        E(movw, 3, O.RING); E(movw, 2, O.RING + N_RING * RING_E)
        a.label("cs_rz"); E(raw, str_reg(0, 4, 3)); E(adds_imm8, 3, 4); E(cmp_reg, 3, 2); E(b_cond, "cs_rz", "lo")
    a.label("cs_x")
    E(raw, popw([4, 5, 6], lr=True))
    E(b_w, CSR_FN)

    # ---- c_bbtick (the Main task's timer service: every pass of its loop)
    a.label("c_bbtick")
    E(raw, pushw([0, 1, 2, 3, 4, 5, 6, 7], lr=True))
    E(bl, "c_bbok"); bc("tk_x", "eq"); E(mov_reg, 4, 0); now(5)
    E(ldrb_imm, 6, 4, O.ST); E(ldrb_imm, 7, 4, O.FL)
    E(ldr_imm, 3, 4, O.NOW); E(str_imm, 5, 4, O.NOW)
    E(movs_imm, 0, F_ARMED); E(orrs_reg, 7, 0); E(strb_imm, 7, 4, O.FL)
    imm32(0, CUR_TCB); E(ldr_imm, 0, 0, 0); E(str_imm, 0, 4, O.MTCB)
    E(lsls_imm, 0, 7, 31 - 4); E(b_cond, "tk_nr", "pl")                                  # (04) the restart asked for
    E(ldrb_imm, 0, 4, O.REQ); E(subs_imm8, 0, 1); E(strb_imm, 0, 4, O.REQ); E(b_cond, "tk_nr", "ne")
    E(bl, "c_bbrst")
    a.label("tk_nr")
    E(lsls_imm, 0, 6, 31); bc("tk_fz", "mi")
    E(cmp_imm, 3, 0); E(b_cond, "tk_g", "eq"); E(cmp_reg, 3, 5); E(b_cond, "tk_g", "hi")   # the main loop's longest gap this boot
    E(subs_reg, 0, 5, 3); E(ldr_imm, 1, 4, O.GMAIN); E(cmp_reg, 0, 1); E(b_cond, "tk_g", "ls"); E(str_imm, 0, 4, O.GMAIN)
    a.label("tk_g")
    E(lsls_imm, 0, 7, 31 - 3); bc("tk_x", "pl")                                          # this boot's first LED frame seen
    E(bl, L["c_ciok"]); E(cmp_imm, 0, 0); bc("tk_x", "eq")
    imm32(0, TRANSPORT); E(movs_imm, 1, 0); E(bl, L["c_cinew"])
    E(ldr_imm, 1, 4, O.PLAY); E(cmp_imm, 0, 0); E(b_cond, "tk_p", "ne")
    E(str_imm, 0, 4, O.PLAY); E(b, "tk_x")
    a.label("tk_p"); E(cmp_imm, 1, 0); E(b_cond, "tk_pp", "ne"); E(movs_imm, 1, 1); E(orrs_reg, 1, 5); E(str_imm, 1, 4, O.PLAY); E(b, "tk_x")
    a.label("tk_pp")                                                                      # playing since r1
    E(ldr_imm, 0, 4, O.LFN); E(cmp_imm, 0, 0); bc("tk_x", "eq")
    E(ldr_imm, 0, 4, O.LF1); E(cmp_reg, 0, 5); bc("tk_x", "hi"); E(cmp_reg, 1, 0); bc("tk_x", "hi")
    E(subs_reg, 0, 5, 0); E(ldr_imm, 1, 4, O.GLED); E(cmp_reg, 0, 1); E(b_cond, "tk_g2", "ls"); E(str_imm, 0, 4, O.GLED)
    a.label("tk_g2"); E(movw, 1, STALL_MS); E(cmp_reg, 0, 1); bc("tk_x", "lo")
    E(movs_imm, 0, ST_FROZEN | ST_PLAY); E(bl, "c_bbfrz"); E(b, "tk_x")
    a.label("tk_fz")
    E(movs_imm, 0, ST_STALL | ST_RESET); E(ands_reg, 0, 6); E(cmp_imm, 0, ST_STALL); E(b_cond, "tk_ns", "ne")
    if B2:
        E(ldr_imm, 0, 4, O.LLIVE); E(str_imm, 0, 4, O.LF1)
        E(cmp_imm, 3, 0); E(b_cond, "tk_dg", "eq"); E(cmp_reg, 3, 5); E(b_cond, "tk_dg", "hi")   # its whole gap in the longest one
        E(subs_reg, 0, 5, 3); E(ldr_imm, 1, 4, O.GMAIN); E(cmp_reg, 0, 1); E(b_cond, "tk_dg", "ls"); E(str_imm, 0, 4, O.GMAIN)
        a.label("tk_dg")
    E(movs_imm, 0, 0); E(strb_imm, 0, 4, O.ST); E(strb_imm, 0, 4, O.NS); E(b, "tk_x")   # a stall that ended: dropped
    a.label("tk_ns")
    E(movs_imm, 0, ST_MANUAL | ST_RESET | ST_FAULT | ST_STALL | ST_WARM); E(tst_reg, 6, 0); bc("tk_x", "ne")
    E(ldrb_imm, 7, 4, O.NS); E(cmp_imm, 7, NSAMP); E(b_cond, "tk_rs", "hs")             # a UI hang: its samples, then the restart
    E(ldr_imm, 0, 4, O.FT); E(subs_reg, 0, 5, 0); E(movs_imm, 1, SAMPLE_MS); E(muls, 1, 7)
    E(cmp_reg, 0, 1); bc("tk_x", "lo"); E(bl, "c_bbsmp"); E(b, "tk_x")
    a.label("tk_rs"); E(bl, "c_bbrst")
    a.label("tk_x"); E(raw, popw([0, 1, 2, 3, 4, 5, 6, 7], lr=True)); E(b_w, L.get("svc", SVC_FN))

    # ---- c_bbled: the LED task's outermost head (ledslim flattens it: pre work with r2 / r3 / r12 only, before the chain; post after it)
    a.label("c_bbled")
    E(push_list, [4], lr=True)
    E(mov_reg, 4, 1)
    imm32(2, RCC_AHB1ENR); E(ldr_imm, 2, 2, 0); E(lsls_imm, 2, 2, 13); E(b_cond, "ld_c", "pl")
    imm32(2, BB); E(ldr_imm, 3, 2, 0); imm32(12, SIG); E(cmp_reg, 3, 12); E(b_cond, "ld_c", "ne")
    E(ldrb_imm, 3, 2, O.ST)
    if B2:                                                                                # a stall in course: the frame's fields kept current
        E(cmp_imm, 3, ST_FROZEN | ST_STALL); E(b_cond, "ld_p", "eq")
    E(lsls_imm, 3, 3, 31); E(b_cond, "ld_c", "mi")
    if B2:
        a.label("ld_p")
    imm32(3, HAL_TICK); E(ldr_imm, 3, 3, 0); E(str_imm, 3, 2, O.LF0)
    E(raw, mov_from_sp(3)); E(str_imm, 3, 2, O.LSP)
    imm32(3, CUR_TCB); E(ldr_imm, 3, 3, 0); E(str_imm, 3, 2, O.LTCB)
    a.label("ld_c"); E(bl, L["prev_led"])
    E(bl, "c_bbok"); E(b_cond, "ld_x", "eq")
    imm32(2, HAL_TICK); E(ldr_imm, 1, 2, 0); E(str_imm, 1, 0, O.LLIVE)
    E(ldrb_imm, 2, 0, O.FL); E(movs_imm, 3, F_LED); E(orrs_reg, 2, 3); E(strb_imm, 2, 0, O.FL)
    E(ldrb_imm, 3, 0, O.ST)
    if B2:
        E(cmp_imm, 3, ST_FROZEN | ST_STALL); E(b_cond, "ld_n", "eq")
    E(lsls_imm, 2, 3, 31); E(b_cond, "ld_f", "mi")
    if B2:
        a.label("ld_n")
    E(str_imm, 1, 0, O.LF1); E(ldr_imm, 2, 0, O.LFN); E(adds_imm8, 2, 1); E(str_imm, 2, 0, O.LFN); E(b, "ld_x")
    a.label("ld_f")                                                                       # frozen: a record to read, unless by hand or a stall in course
    E(movs_imm, 2, ST_MANUAL); E(tst_reg, 3, 2); E(b_cond, "ld_x", "ne")
    E(movs_imm, 2, ST_STALL | ST_RESET); E(ands_reg, 2, 3); E(cmp_imm, 2, ST_STALL); E(b_cond, "ld_x", "eq")
    E(movs_imm, 2, 0); E(lsls_imm, 1, 1, 23); E(b_cond, "ld_d", "pl"); E(movs_imm, 2, COL_SHOW)   # bit 8 of the ms: 256 ms on / off
    a.label("ld_d"); E(movs_imm, 1, 2 * LED_SAVE); E(raw, strh_reg(2, 4, 1))
    a.label("ld_x"); E(pop_list, [4], pc=True)

    # ---- c_bbrec(r2 = kind, r3 = id, r1 = the caller's SP): one breadcrumb (the head pushed r0-r6 / LR); a knob's repeats fold
    a.label("c_bbrec")
    E(push_list, [], lr=True)
    E(mov_reg, 6, 1); E(bl, "c_bbok"); E(b_cond, "rc_x", "eq"); E(mov_reg, 4, 0); E(mov_reg, 1, 6)
    E(ldrb_imm, 0, 4, O.ST); E(lsls_imm, 0, 0, 31); E(b_cond, "rc_x", "mi")
    now(5); E(str_imm, 5, 4, O.ITIME); E(str_imm, 1, 4, O.ISP)
    imm32(0, CUR_TCB); E(ldr_imm, 0, 0, 0); E(str_imm, 0, 4, O.ITCB)
    E(ldrb_imm, 6, 4, O.RI)
    E(cmp_imm, 2, K_KNOB); E(b_cond, "rc_n", "ne")
    E(subs_imm8, 6, 1); E(lsls_imm, 6, 6, 28); E(lsrs_imm, 6, 6, 28)                      # the previous entry
    E(lsls_imm, 0, 6, 3); E(adds_reg, 0, 0, 4); E(movw, 1, O.RING); E(adds_reg, 0, 0, 1)
    E(ldrb_imm, 1, 0, 4); E(cmp_imm, 1, K_KNOB); E(b_cond, "rc_p", "ne"); E(ldrb_imm, 1, 0, 5); E(cmp_reg, 1, 3); E(b_cond, "rc_p", "ne")
    E(str_imm, 5, 0, 0); E(b, "rc_x")
    a.label("rc_p"); E(ldrb_imm, 6, 4, O.RI)
    a.label("rc_n")
    E(lsls_imm, 0, 6, 3); E(adds_reg, 0, 0, 4); E(movw, 1, O.RING); E(adds_reg, 0, 0, 1)
    E(str_imm, 5, 0, 0); E(strb_imm, 2, 0, 4); E(strb_imm, 3, 0, 5)
    imm32(1, CTRL); E(ldr_imm, 1, 1, VIEW); E(strh_imm, 1, 0, 6)
    E(adds_imm8, 6, 1); E(lsls_imm, 6, 6, 28); E(lsrs_imm, 6, 6, 28); E(strb_imm, 6, 4, O.RI)
    a.label("rc_x"); E(pop_list, [], pc=True)

    # ---- the input heads: r0-r6 / LR pushed, the breadcrumb, popped, then the stock's entry
    for addr, kind, target in ENTRIES:
        a.label(f"c_bbin_{kind}")
        E(raw, pushw([0, 1, 2, 3, 4, 5, 6], lr=True))
        if kind == "pad":                                                                 # (ctx, pad, vel, on)
            E(movs_imm, 2, K_PADUP); E(cmp_imm, 3, 0); E(b_cond, f"in_{kind}", "eq"); E(movs_imm, 2, K_PAD)
        elif kind == "btn":                                                               # (ctx, code, down)
            E(cmp_imm, 2, 0); E(b_cond, "in_rel", "eq"); E(movs_imm, 2, K_PRESS); E(b, f"in_{kind}")
            a.label("in_rel"); E(movs_imm, 2, K_RELEASE)
        else:                                                                             # (ctx, knob, delta)
            E(movs_imm, 2, K_KNOB)
        a.label(f"in_{kind}")
        E(mov_reg, 3, 1); E(raw, mov_from_sp(1)); E(bl, "c_bbrec")
        E(raw, popw([0, 1, 2, 3, 4, 5, 6], lr=True))
        E(b_w, target)

    # ---- c_bbpln (the stock's system reset, 0x08043696: dsb; the AIRCR write; b .): an install / update, not a crash
    a.label("c_bbpln")
    E(bl, "c_bbok"); E(b_cond, "pl_x", "eq")
    E(ldrb_imm, 1, 0, O.FL); E(movs_imm, 2, F_PLANNED); E(orrs_reg, 1, 2); E(strb_imm, 1, 0, O.FL)
    a.label("pl_x"); E(raw, DSB); E(b_w, PLAN_SITE + 4)

    # ---- c_bbsx (the incoming SysEx dispatcher, in front of fwid's c_fwin): exact lengths; anything else goes on
    a.label("c_bbsx")
    E(push_list, [0, 1, 2, 3, 4, 5, 6], lr=True)
    E(ldr_imm, 4, 1, 0); E(ldr_imm, 5, 1, 4); E(mov_reg, 6, 0)
    for i, v in enumerate(RD.SIG):
        E(ldrb_imm, 3, 4, i); E(cmp_imm, 3, v); bc("sx_fwd", "ne")
    E(ldrb_imm, 3, 4, 4)
    E(cmp_imm, 3, 1); E(b_cond, "sx_c1", "ne"); E(cmp_imm, 5, LEN_READ); bc("sx_fwd", "ne"); E(b, "sx_rd")
    a.label("sx_c1"); E(cmp_imm, 5, LEN_CMD); bc("sx_fwd", "ne")
    E(cmp_imm, 3, 2); E(b_cond, "sx_clr", "eq"); E(cmp_imm, 3, 3); E(b_cond, "sx_cap", "eq"); E(cmp_imm, 3, 4); bc("sx_fwd", "ne")
    a.label("sx_cap")                                                                     # 03 / 04: a hand capture unless frozen
    E(bl, "c_bbok"); bc("sx_no", "eq")
    E(push_list, [4, 5])
    E(mov_reg, 4, 0); now(5)
    E(ldrb_imm, 0, 4, O.ST); E(lsls_imm, 0, 0, 31); E(b_cond, "sx_f", "mi")
    E(movs_imm, 0, ST_FROZEN | ST_MANUAL); E(bl, "c_bbfrz")
    a.label("sx_f")
    E(pop_list, [4, 5])
    E(ldrb_imm, 3, 4, 4); E(cmp_imm, 3, 4); E(b_cond, "sx_st", "ne")
    E(bl, "c_bbok"); E(movs_imm, 1, REQ_TICKS); E(strb_imm, 1, 0, O.REQ)                 # 04: the restart a little later
    E(ldrb_imm, 1, 0, O.FL); E(movs_imm, 2, F_REQ); E(orrs_reg, 1, 2); E(strb_imm, 1, 0, O.FL)
    a.label("sx_st"); E(bl, "c_bbok"); E(ldrb_imm, 1, 0, O.ST); E(strb_imm, 1, 4, 7); E(b, "sx_ok")
    a.label("sx_clr")                                                                     # 02: clear (the signature and the live words kept)
    E(bl, "c_bbok"); E(b_cond, "sx_no", "eq")
    E(push_list, [4, 5, 6, 7])
    E(mov_reg, 7, 0)
    for k, o in enumerate(LIVE):                                                          # keep the live words in r1 / r2 / r3 / r4 / r5
        E(ldr_imm, 1 + k, 7, o)
    E(movs_imm, 0, 0); E(movs_imm, 6, 4); E(movw, 12, SIZE)
    a.label("sx_cz"); E(raw, str_reg(0, 7, 6)); E(adds_imm8, 6, 4); E(cmp_reg, 6, 12); E(b_cond, "sx_cz", "lo")
    for k, o in enumerate(LIVE):
        E(str_imm, 1 + k, 7, o)
    E(movs_imm, 0, FMT); E(strb_imm, 0, 7, O.FMT)
    E(pop_list, [4, 5, 6, 7])
    E(movs_imm, 1, 0); E(strb_imm, 1, 4, 7); E(b, "sx_ok")
    a.label("sx_no"); E(movs_imm, 1, 0); E(strb_imm, 1, 4, 7)
    a.label("sx_ok")
    E(ldrb_imm, 3, 4, 4); E(adds_imm8, 3, 0x40); E(strb_imm, 3, 4, 4); E(movs_imm, 3, 1); E(strb_imm, 3, 4, 6)
    E(movs_imm, 3, 0)
    for k in range(8, LEN_CMD - 1):
        E(strb_imm, 3, 4, k)
    E(movs_imm, 3, 0xF7); E(strb_imm, 3, 4, LEN_CMD - 1); E(movs_imm, 5, LEN_CMD); E(b, "sx_send")
    a.label("sx_rd")                                                                      # 01: chunk c (byte 6) as nibbles from byte 8
    E(movs_imm, 3, 0x41); E(strb_imm, 3, 4, 4)
    E(bl, "c_bbok"); E(ldrb_imm, 1, 4, 6); E(movs_imm, 2, 0); E(cmp_imm, 0, 0); E(b_cond, "sx_r0", "eq")
    E(cmp_imm, 1, SIZE // CHUNK); E(b_cond, "sx_r0", "hs"); E(movs_imm, 2, 1)
    a.label("sx_r0"); E(strb_imm, 2, 4, 7)
    E(lsls_imm, 1, 1, 6); E(adds_reg, 1, 1, 0)                                          # r1 = BB + 64 c (unread when r2 = 0)
    E(mov_reg, 0, 4); E(adds_imm8, 0, 8); E(movs_imm, 3, 0)
    a.label("sx_rl")
    E(movs_imm, 5, 0); E(cmp_imm, 2, 0); E(b_cond, "sx_rz", "eq"); E(raw, ldrb_reg(5, 1, 3))
    a.label("sx_rz"); E(lsrs_imm, 2, 5, 4); E(strb_imm, 2, 0, 0); E(lsls_imm, 5, 5, 28); E(lsrs_imm, 5, 5, 28); E(strb_imm, 5, 0, 1)
    E(ldrb_imm, 2, 4, 7); E(adds_imm8, 0, 2); E(adds_imm8, 3, 1); E(cmp_imm, 3, CHUNK); E(b_cond, "sx_rl", "lo")
    E(movs_imm, 3, 0xF7); E(strb_imm, 3, 0, 0); E(movs_imm, 5, LEN_READ)
    a.label("sx_send")
    E(raw, h(0xB082)); E(raw, h(0x9400)); E(raw, h(0x9501))                               # sub sp, #8; str r4, [sp]; str r5, [sp, #4]
    imm32(0, L["router_ptr"]); E(ldr_imm, 0, 0, 0)
    E(movs_imm, 1, 1); E(raw, h(0x40B1))                                                  # lsls r1, r6 -> 1 << port
    E(raw, h(0xAA00)); E(bl, RD.ROUTER)                                                   # add r2, sp, #0
    E(raw, h(0xB002))                                                                     # add sp, #8
    E(pop_list, [0, 1, 2, 3, 4, 5, 6], pc=True)
    a.label("sx_fwd")
    E(raw, popw([0, 1, 2, 3, 4, 5, 6], lr=True)); E(b_w, L["sx_cont"])

    # ---- exceptions: the stubs (r1 = EXC_RETURN, r2 = the frame, MSP / PSP by its bit 2; r4-r7 / LR pushed), then the stock's handler
    MRS_MSP2, MRS_PSP2 = h(0xF3EF) + h(0x8208), h(0xF3EF) + h(0x8209)
    TST_LR4, ITE_EQ = h(0xF01E) + h(0x0F04), h(0xBF0C)

    def stub(lab, vec_no, body, orig):
        a.label(lab)
        E(raw, h(0x4671)); E(raw, TST_LR4); E(raw, ITE_EQ); E(raw, MRS_MSP2); E(raw, MRS_PSP2)   # mov r1, lr
        E(raw, pushw([4, 5, 6, 7], lr=True)); E(movs_imm, 0, vec_no); E(bl, body)
        E(raw, popw([4, 5, 6, 7], lr=True)); E(b_w, orig)
    for v in FAULT_VECS:
        stub(f"c_bbv{v}", v, "c_bbfltc", L[f"vec{v}"])
    stub("c_bbsys", SYSTICK_VEC, "c_bbsysc", L[f"vec{SYSTICK_VEC}"])

    # ---- c_bbcap(r0 = state, r1 = the exception frame, r2 = 1: the frame's registers too; r4 = BB, r5 = now): a capture from a handler
    a.label("c_bbcap")
    E(push_list, [6, 7], lr=True); E(mov_reg, 6, 1); E(mov_reg, 7, 2)
    E(strb_imm, 0, 4, O.ST)
    E(ldr_imm, 0, 4, O.NOW); E(subs_reg, 0, 5, 0); E(str_imm, 0, 4, O.STALL)
    E(bl, "c_bbcom")
    imm32(1, CUR_TCB); E(ldr_imm, 1, 1, 0); E(str_imm, 1, 4, O.RTCB)
    addr_of(0, O.TCB); E(ldr_imm, 1, 4, O.RTCB); E(movs_imm, 2, N_TCB); E(bl, "c_bbcpy")
    E(mov_reg, 0, 6); E(movs_imm, 1, 32); E(bl, "c_bbval"); E(mov_reg, 6, 0); E(str_imm, 6, 4, O.LTOS)
    E(movs_imm, 0, 0); E(movs_imm, 1, 0); E(cmp_imm, 6, 0); E(b_cond, "cp_pw", "eq")
    E(ldr_imm, 0, 6, 24); E(ldr_imm, 1, 6, 20)
    a.label("cp_pw")
    E(str_imm, 0, 4, O.RPC); E(str_imm, 1, 4, O.RLR); E(raw, str_w(0, 4, O.PC)); E(raw, str_w(1, 4, O.PC + 4))
    E(movs_imm, 0, 1); E(cmp_imm, 7, 0); E(b_cond, "cp_ns", "eq"); E(cmp_imm, 6, 0); E(b_cond, "cp_ns", "eq")
    for k, (x, y) in enumerate(((0, 4), (8, 12), (16, 28)), 1):                           # r0 / r1, r2 / r3, r12 / xPSR
        E(ldr_imm, 0, 6, x); E(raw, str_w(0, 4, O.PC + 8 * k)); E(ldr_imm, 0, 6, y); E(raw, str_w(0, 4, O.PC + 8 * k + 4))
    E(movs_imm, 0, 4)
    a.label("cp_ns"); E(strb_imm, 0, 4, O.NS)
    addr_of(0, O.STK1); E(mov_reg, 1, 6); E(movw, 2, N_STK1); E(bl, "c_bbcpy")
    E(ldr_imm, 0, 4, O.MTCB); E(bl, "c_bbtos"); E(str_imm, 0, 4, O.ITOS)
    addr_of(0, O.STK2); E(ldr_imm, 1, 4, O.ITOS); E(movs_imm, 2, N_STK2); E(bl, "c_bbcpy")
    E(pop_list, [6, 7], pc=True)

    # ---- c_bbfltc(r0 = the vector, r1 = EXC_RETURN, r2 = the frame): the first fault captured, then our restart
    a.label("c_bbfltc")
    E(push_list, [], lr=True); E(mov_reg, 5, 0); E(mov_reg, 6, 1); E(mov_reg, 7, 2)
    E(bl, "c_bbok"); E(b_cond, "fl_x", "eq"); E(mov_reg, 4, 0)
    if B2:
        E(ldrb_imm, 0, 4, O.ST); E(lsls_imm, 1, 0, 31); E(b_cond, "fl_c", "pl")
        E(movs_imm, 1, ST_STALL | ST_RESET); E(ands_reg, 1, 0); E(cmp_imm, 1, ST_STALL); E(b_cond, "fl_r", "ne")
        a.label("fl_c")
    else:
        E(ldrb_imm, 0, 4, O.ST); E(lsls_imm, 0, 0, 31); E(b_cond, "fl_r", "mi")
    E(lsls_imm, 1, 6, 24); E(lsrs_imm, 1, 1, 16); E(orrs_reg, 1, 5); E(str_imm, 1, 4, O.XTRA)   # the vector | EXC_RETURN's low byte << 8
    imm32(3, SCB_CFSR); E(ldr_imm, 0, 3, 0); E(str_imm, 0, 4, O.CFSR); E(ldr_imm, 1, 3, 4); E(str_imm, 1, 4, O.HFSR)
    E(lsls_imm, 0, 0, 24); E(ldr_imm, 1, 3, 16); E(b_cond, "fl_a", "pl"); E(ldr_imm, 1, 3, 12)   # MMARVALID: MMFAR, else BFAR
    a.label("fl_a"); E(str_imm, 1, 4, O.FADR)
    now(5); E(movs_imm, 0, ST_FROZEN | ST_FAULT); E(mov_reg, 1, 7); E(movs_imm, 2, 1); E(bl, "c_bbcap")
    a.label("fl_r"); E(bl, "c_bbrst")
    a.label("fl_x"); E(pop_list, [], pc=True)

    # ---- c_bbsysc(r1 = EXC_RETURN, r2 = the frame): the main loop's heartbeat (O.NOW, c_bbtick's)
    a.label("c_bbsysc")
    E(push_list, [], lr=True); E(mov_reg, 6, 2)
    E(bl, "c_bbok"); E(b_cond, "sy_x", "eq"); E(mov_reg, 4, 0)
    E(ldrb_imm, 0, 4, O.FL); E(lsls_imm, 0, 0, 31); E(b_cond, "sy_x", "pl")             # armed: the main loop ran this boot
    now(5); E(ldrb_imm, 7, 4, O.ST)
    E(ldr_imm, 0, 4, O.NOW); E(cmp_imm, 0, 0); E(b_cond, "sy_x", "eq"); E(cmp_reg, 0, 5); E(b_cond, "sy_x", "hi")
    E(subs_reg, 3, 5, 0)                                                                  # r3 = the main loop's gap
    E(lsls_imm, 0, 7, 31); E(b_cond, "sy_f", "mi")
    E(movw, 1, STALL2_MS); E(cmp_reg, 3, 1); E(b_cond, "sy_x", "lo")
    E(movs_imm, 0, ST_FROZEN | ST_STALL); E(mov_reg, 1, 6); E(movs_imm, 2, 0); E(bl, "c_bbcap"); E(b, "sy_x")
    a.label("sy_f")                                                                       # a stall in course: samples; the unit dead?
    E(movs_imm, 0, ST_STALL | ST_RESET); E(ands_reg, 0, 7); E(cmp_imm, 0, ST_STALL); E(b_cond, "sy_x", "ne")
    E(ldr_imm, 0, 4, O.PLAY); E(cmp_imm, 0, 0); E(b_cond, "sy_s", "eq")
    E(movw, 1, DEAD_MS); E(cmp_reg, 3, 1); E(b_cond, "sy_d", "hs")
    E(movw, 1, DEAD2_MS); E(cmp_reg, 3, 1); E(b_cond, "sy_s", "lo")
    E(ldr_imm, 0, 4, O.LLIVE); E(subs_reg, 0, 5, 0); E(cmp_reg, 0, 1); E(b_cond, "sy_s", "lo")
    a.label("sy_d"); E(bl, "c_bbrst")
    a.label("sy_s")
    E(ldrb_imm, 7, 4, O.NS); E(cmp_imm, 7, NSAMP); E(b_cond, "sy_x", "hs")
    E(ldr_imm, 0, 4, O.FT); E(subs_reg, 0, 5, 0); E(movs_imm, 1, SAMPLE_MS); E(muls, 1, 7); E(cmp_reg, 0, 1); E(b_cond, "sy_x", "lo")
    E(mov_reg, 0, 6); E(movs_imm, 1, 32); E(bl, "c_bbval"); E(movs_imm, 1, 0); E(movs_imm, 2, 0); E(cmp_imm, 0, 0); E(b_cond, "sy_w", "eq")
    E(ldr_imm, 1, 0, 24); E(ldr_imm, 2, 0, 20)
    a.label("sy_w"); E(lsls_imm, 3, 7, 3); E(adds_reg, 3, 3, 4); E(raw, str_w(1, 3, O.PC)); E(raw, str_w(2, 3, O.PC + 4))
    E(adds_imm8, 7, 1); E(strb_imm, 7, 4, O.NS)
    a.label("sy_x"); E(pop_list, [], pc=True)
    return a.assemble()


# OPT bb2 (RH107; the adversarial review of 2026-11-22):
#   * a stall that ends counts its whole gap in GMAIN (the longest main-loop gap stayed under the 1.5 s limit: every longer one became a stall
#     and was dropped uncounted), and during a stall in course the LED head keeps LF0 / LSP / LTCB / LF1 / LFN current (a UI hang caught after a
#     dropped stall read as «finished its last frame»: the review of 2026-11-21);
#   * a stall that ends refreshes LF1 from LLIVE: c_bbled does not write LF1 while frozen, so the pass after the drop saw the whole stall as a
#     panel gap (16.5-30 s stalls with the panel alive ended in a false «panel hung» restart; GLED inflated);
#   * a fault during a stall still in course (FROZEN | STALL, no RESET) is captured over it: before, any frozen state skipped the capture and
#     the record said «stall» with no vector, CFSR or frame;
#   * c_bbcpy copies word by word up to the end of RAM: a frame on the main stack (an ISR) less than 368 B from 0x20050000 gave all zeros;
#   * a boot with nothing frozen empties the breadcrumbs (ring, RI, ITIME): a planned or our own restart kept the old boot's entries, with their
#     larger ms, and the app listed them as the latest.


def install(img, report, base_addr):
    """Append the code; hooks: the reset-cause read, the Main task's timer service, the stock's system reset, the controller's pad / button /
    knob thunks, the SysEx dispatcher (in front of fwid), vectors 3-6 and SysTick; the LED head is reached by ledslim (prev_led)."""
    import rhbuild
    BASE = rhbuild.BASE
    assert rhbuild.OPT.get("bbkeep"), "blackbox: xlanes must keep its lanes below the record (OPT bbkeep)"
    import xlanes
    bk = [(s, n) for s, n, k, _ in xlanes.REGS if k == xlanes.K_BKP][0]
    assert bk[0] == BKP and BKP + xlanes.bkp_slots() * xlanes.SLOT <= BB, "blackbox: the record overlaps xlanes' backup SRAM slots"
    for k in ("modhost", "bootrec", "stallprof", "deadprobe", "icprobe", "bkprobe", "resmap", "clkprobe"):
        assert k not in report, f"blackbox: not with {k}"
    L = dict(prev_led=rhbuild.bl_target(img, CI.LED_CALLS[0]), router_ptr=struct.unpack_from("<I", img, RD.ROUTER_LIT - BASE)[0],
             c_ciok=int(report["countin"]["labels"]["c_ciok"], 16), c_cinew=int(report["countin"]["labels"]["c_cinew"], 16))
    assert all(rhbuild.bl_target(img, c) == L["prev_led"] for c in CI.LED_CALLS)
    L["sx_cont"] = rhbuild.bw_target(img, RD.HOOK)
    L["svc"] = rhbuild.bl_target(img, SVC_SITE)                            # the stock's, or a head installed before (RH113: fxseq's fxmute)
    assert L["sx_cont"] == int(report["fwid"]["labels"]["c_fwin"], 16), "blackbox: in front of fwid"
    stock = rhbuild.load_stock()
    for v in FAULT_VECS + (SYSTICK_VEC,):
        L[f"vec{v}"] = struct.unpack_from("<I", img, 4 * v)[0] & ~1
        assert struct.unpack_from("<I", img, 4 * v)[0] == struct.unpack_from("<I", stock, 4 * v)[0], f"blackbox: vector {v} taken"
    code, labels = arm_code(base_addr, L)
    img += bytes([0xFF]) * (base_addr - BASE - len(img)) + code
    while len(img) % 4:
        img += bytes([0xFF])
    rhbuild.patch(img, CSR_SITE, f"bl #{CSR_FN:#x}", bl(CSR_SITE, labels["c_bbcsr"]))
    rhbuild.patch(img, SVC_SITE, f"bl #{L['svc']:#x}", bl(SVC_SITE, labels["c_bbtick"]))
    rhbuild.patch(img, PLAN_SITE, "dsb sy", b_w(PLAN_SITE, labels["c_bbpln"]))
    for addr, kind, target in ENTRIES:
        rhbuild.patch(img, addr, f"b.w #{target:#x}", b_w(addr, labels[f"c_bbin_{kind}"]))
    rhbuild.patch(img, RD.HOOK, f"b.w #{L['sx_cont']:#x}", b_w(RD.HOOK, labels["c_bbsx"]))
    for c in CI.LED_CALLS:
        rhbuild.patch(img, c, f"bl #{L['prev_led']:#x}", bl(c, labels["c_bbled"]))
    for v in FAULT_VECS:
        rhbuild.patch_word(img, BASE + 4 * v, L[f"vec{v}"] | 1, labels[f"c_bbv{v}"] | 1)
    rhbuild.patch_word(img, BASE + 4 * SYSTICK_VEC, L[f"vec{SYSTICK_VEC}"] | 1, labels["c_bbsys"] | 1)
    report["blackbox"] = dict(bb=hex(BB), size=SIZE, fmt=hex(FMT), prev_led=hex(L["prev_led"]), sx_cont=hex(L["sx_cont"]),
                              vectors={str(v): hex(L[f"vec{v}"]) for v in FAULT_VECS + (SYSTICK_VEC,)}, off=OFF,
                              labels={k: hex(v) for k, v in labels.items() if k.startswith("c_")})
    return labels, code
