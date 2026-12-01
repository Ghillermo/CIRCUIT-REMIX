"""Flash from our call sites (MIT; RH105; the user, 2026-11-20: «Flash helpers first», «make them work on Rhythm, not necessarily a direct port»).

CIRCUIT-HACKS' Alpha 7.07 folds common call idioms into shared helpers.  Measured on RH104's own code (1 335 calls), the Rhythm's idioms
are others, and most of them are a call to one of our getters followed by `cmp r0, #0`; several of those getters already return with the
Z flag saying whether r0 is 0.  So two things, both in thumb.py's compact assembler (with OPT outline):
  * ZGET: a `cmp r0, #0` right after a call to a getter that returns Z = (r0 == 0) is dropped, when the flags it leaves are only read by
    eq / ne.  No helper, no stack, two cycles less.  OPT zret makes the four getters that ended with a load (c_rst, c_cishift, c_spshift,
    c_syb) end with that compare.  zcheck() proves the rule on the final image for the function every such call reaches (a later module may
    point a call elsewhere: autoinit's c_aiauto), else the build fails.
  * KEYS: the other repeated idioms (the stock's parameter pointer 0x0803FC58 with `movs r1, #k` and a load, our getters compared with 8
    or 4, ...) go through one helper each, as in Hacks: `bl helper`, the helper does the same (4 B more stack while the callee runs).
While the build runs, a folded call goes to a placeholder in the bootloader's range (thumb.OUT_BASE + 4 i: never a real target); install()
(the last module) writes the helpers and points every call at a placeholder to its helper.
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import thumb  # noqa: E402
from thumb import Asm, b_w, bl, pop_list, push_list  # noqa: E402

PARAM_GET = 0x0803FC58                       # the stock: (store, k) -> the address of parameter k
PARAM_PEEK = 0x0803FC6C                      # the same without side effects
# our functions that return Z = (r0 == 0) (found with zcheck on RH104's image; the last four with OPT zret); zcheck proves them again
ZGET = (
    "c_ciok", "c_rram", "c_rrt", "c_gpmst", "c_spst", "c_airam", "c_mxram", "c_pcrule", "c_srst", "c_arpat", "c_sypage", "c_mxrecing",
    "c_syram", "c_s0snd", "c_mxro", "c_fmon", "c_plis", "c_dqon", "c_pcvalid", "c_skok", "c_gmram", "c_psint", "c_qzst", "c_skblk",
    "c_sgram", "c_soram", "c_fxmix", "c_pmk", "c_dqui", "c_dadel", "c_tcst", "c_pgst", "c_spblk", "c_gnram", "c_gpst", "c_gpgran",
    "c_gmis", "c_arram", "c_evon", "c_smram", "c_mxrw", "c_mxhb", "c_mmshow", "c_fxis", "c_lpok", "c_lnaddr", "c_lnget", "c_pcrep",
    "c_pcmix2", "c_daraw", "c_amptr", "c_csraw", "c_tcblk", "c_ckclear", "c_scok", "c_kbblk", "c_pgsetup", "c_cpok", "c_spok",
    "c_sqblk", "c_sqok", "c_gpblk", "c_gnblk", "c_sfst", "c_sghit", "c_arvel", "c_slram", "c_s0on", "c_ckready", "c_ckabort",
    "c_aiph", "c_aihas", "c_sdram", "c_mxhit", "c_mxpos", "c_psram", "c_rpfm", "c_rpnib", "c_rpsn", "c_fxrec", "c_lpgrid", "c_khon",
    "c_khcmp", "c_qmmix", "c_ctok", "c_poset", "c_poview", "c_pcchained", "c_cskeys", "c_thblk", "c_srr0", "c_srocc", "c_srfun",
    "c_sfok", "c_sgget", "c_liram", "c_sydual", "ew_rv", "c_ckmark", "c_sostock", "c_soold", "c_frram", "ai_zero", "c_mxhok",
    "c_mxfree", "c_mxcl", "c_mmmute", "c_rpload", "c_lnhealth", "c_rst", "c_cishift", "c_spshift", "c_syb"
)


def _p(fn, *a):
    return (fn, tuple(a))


MOVS1 = lambda k: _p("movs_imm", 1, k)       # noqa: E731
LDB0, LDW0, LDB1 = _p("ldrb_imm", 0, 0, 0), _p("ldr_imm", 0, 0, 0), _p("ldrb_imm", 1, 0, 0)
CMP0 = lambda k: _p("cmp_imm", 0, k)         # noqa: E731
# the keys folded (from RH104's sites; (T, prefix, suffix 1, suffix 2)): each saves more than its helper costs
KEYS = {
    (PARAM_GET, MOVS1(0), LDB0, CMP0(0)), (PARAM_GET, MOVS1(0), LDB0, None), (PARAM_GET, MOVS1(2), LDW0, None),
    (PARAM_GET, MOVS1(0), LDB1, None), (PARAM_GET, MOVS1(1), LDB0, CMP0(0)), (PARAM_GET, MOVS1(1), LDB0, None),
    (PARAM_GET, MOVS1(0), LDW0, None), (PARAM_GET, MOVS1(3), None, None), (PARAM_GET, MOVS1(0), None, None),
    (PARAM_GET, MOVS1(2), LDB0, None), (PARAM_GET, MOVS1(1), None, None),
    (PARAM_PEEK, MOVS1(0), LDB0, CMP0(0)), (PARAM_PEEK, MOVS1(0), LDB0, CMP0(7)), (PARAM_PEEK, MOVS1(0), LDB0, None),
    ("c_spview", None, CMP0(8), None), ("c_gpmopen", None, CMP0(8), None), (0x0805800E, None, CMP0(8), None),
    ("c_syslot", _p("mov_reg", 0, 4), CMP0(4), None), ("c_syslot", _p("mov_reg", 0, 4), None, None),
    ("c_cinew", MOVS1(0), CMP0(0), None), ("c_cinew", MOVS1(0), CMP0(9), None), ("c_cinew", MOVS1(0), None, None),
    ("c_cinew", MOVS1(1), None, None),
    ("c_gpw", _p("movs_imm", 2, 0), None, None), (0x0803FBEC, _p("mov_reg", 0, 4), None, None),
}
NAMES = sorted(set(ZGET) | {k[0] for k in KEYS if isinstance(k[0], str)})
OUT_KEEP = {"c_arvel": 0x40}                 # labels whose next bytes another module reads or retargets (autoinit: c_arvel's bl c_cishift)


def accept(key):
    return key in KEYS


def start(b):
    """rhbuild.Build.__init__ with OPT outline: the assembler's switches, the names' addresses forgotten (each pass places things anew)"""
    thumb.OUTLINE = accept
    thumb.ZGET = frozenset(ZGET)
    thumb.OUT_KEEP = OUT_KEEP
    thumb.OUT_NAMES = {n: None for n in NAMES}
    thumb.ZSITES = {}
    thumb.OUT_OURS = lambda base: base >= b.cave_start or (b._zone is not None and b._zone[0] <= base < b._zone[1])


# ---- the Z rule, proved on the final image
def zcheck(img, addr, base, memo=None, depth=0):
    """True when every return of the function at addr leaves Z = (r0 == 0).  An abstract walk over its instructions: the flags are R0
    (Z says r0 == 0), Z0 / Z1 (known) or unknown; r0 is zero, not zero or unknown; a branch on R0 refines r0 on each side."""
    import capstone
    memo = {} if memo is None else memo
    if addr in memo:
        return memo[addr]
    memo[addr] = False                                                    # (a cycle: not proved)
    md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB)
    md.detail = True

    def ins(a):
        o = a - base
        if not 0 <= o < len(img) - 2:
            return None
        return next(md.disasm(bytes(img[o:o + 4]), a), None)

    def word(a):
        o = a - base
        return struct.unpack_from("<I", img, o)[0] if 0 <= o <= len(img) - 4 else None

    def ok(st):
        f, r = st
        return f == "R0" or (f == "Z0" and r == "NZ") or (f == "Z1" and r == "Z")

    def fixed(st):                                                        # the flags as known values, when r0 is known
        f, r = st
        if f == "R0" and r in ("Z", "NZ"):
            return ("Z1" if r == "Z" else "Z0"), r
        return st

    todo, seen, steps = [(addr, ("?", "?"))], set(), 0
    while todo:
        a, st = todo.pop()
        while True:
            if (a, st) in seen:
                break
            seen.add((a, st)); steps += 1
            if steps > 2000:
                return False
            i = ins(a)
            if i is None:
                return False
            m, op = i.mnemonic, i.op_str
            reads, writes = i.regs_access()
            wn = {i.reg_name(x) for x in writes}
            nxt = a + i.size
            if m == "bx" and op == "lr" or (m.startswith("pop") and "pc" in wn):
                if "r0" in wn:
                    return False
                if not ok(st):
                    return False
                break
            if m.startswith("it"):
                return False
            if m in ("b", "b.w"):
                a = int(op.lstrip("#"), 16)                                   # (a tail call too: its code is followed as ours)
                continue
            if m in ("beq", "bne"):
                t = int(op.lstrip("#"), 16)
                f, r = st
                if f == "R0":
                    za, zb = ("R0", "Z"), ("R0", "NZ")                        # Z set: r0 == 0
                    taken, fall = (za, zb) if m == "beq" else (zb, za)
                elif f in ("Z0", "Z1"):
                    z = f == "Z1"
                    if (m == "beq") == z:
                        a = t
                        continue
                    a = nxt
                    continue
                else:
                    taken = fall = st
                todo.append((t, taken))
                a, st = nxt, fall
                continue
            if m.startswith("b") and m not in ("bl", "blx", "bic", "bics", "bfi", "bfc", "bkpt") and m[1:3] in thumb.COND:
                todo.append((int(op.lstrip("#"), 16), st))
                a = nxt
                continue
            if m in ("cbz", "cbnz"):
                rn, t = op.split(", ")
                t = int(t.lstrip("#"), 16)
                if rn == "r0":
                    f, _ = st
                    zr, nz = (f, "Z"), (f, "NZ")
                    todo.append((t, zr if m == "cbz" else nz))
                    st = nz if m == "cbz" else zr
                else:
                    todo.append((t, st))
                a = nxt
                continue
            if m == "bl":
                t = int(op.lstrip("#"), 16)
                st = ("R0" if depth < 6 and zcheck(img, t, base, memo, depth + 1) else "?", "?")
                a = nxt
                continue
            if m.startswith("blx"):
                st = ("?", "?")
                a = nxt
                continue
            if "pc" in wn:
                return False                                              # (mov pc, ldr pc, a table branch ...)
            setsf = bool(getattr(i, "update_flags", False)) or m in ("cmp", "cmn", "tst", "teq")
            if m == "cmp" and op == "r0, #0" or m == "tst" and op == "r0, r0":
                st = ("R0", st[1])
            elif setsf and "r0" in wn:
                v = "?"
                if m == "movs" and op.startswith("r0, #"):
                    v = "Z" if int(op.split("#")[1], 0) == 0 else "NZ"
                st = ("R0", v)
            elif setsf:
                st = ("?", st[1])
            elif "r0" in wn:
                f, _ = fixed(st)
                if f == "R0":
                    f = "?"
                v = "?"
                if m == "ldr" and op.startswith("r0, [pc, #"):
                    w = word(((a + 4) & ~3) + int(op.split("#")[1].rstrip("]"), 0))
                    v = "?" if w is None else "Z" if w == 0 else "NZ"
                elif m == "movw" and op.startswith("r0, #"):
                    v = "Z" if int(op.split("#")[1], 0) == 0 else "NZ"
                elif m == "movt" and op.startswith("r0, #"):
                    v = "NZ" if int(op.split("#")[1], 0) else ("NZ" if st[1] == "NZ" else "?")
                elif m in ("adds", "add") and op.startswith("r0, sp"):
                    v = "NZ"
                st = (f, v)
            a = nxt
    memo[addr] = True
    return True


def helper(a, key):
    T, pre, s1, s2 = key
    E = a.emit
    tgt = T if isinstance(T, int) else thumb.OUT_NAMES[T]
    assert tgt, f"outline: {T} has no address"
    if pre is not None:
        pfn = getattr(thumb, pre[0])
    if s1 is None:
        E(pfn, *pre[1]); E(b_w, tgt)
        return
    E(push_list, [], lr=True)
    if pre is not None:
        E(pfn, *pre[1])
    E(bl, tgt)
    for s in (s1, s2):
        if s is not None:
            E(getattr(thumb, s[0]), *s[1])
    E(pop_list, [], pc=True)


def _bl_at(img, o):
    h1, h2 = struct.unpack_from("<HH", img, o)
    if h1 & 0xF800 != 0xF000 or h2 & 0xD000 != 0xD000:
        return None
    s = (h1 >> 10) & 1
    j1, j2 = (h2 >> 13) & 1, (h2 >> 11) & 1
    i1, i2 = 1 - (j1 ^ s), 1 - (j2 ^ s)
    off = s << 24 | i1 << 23 | i2 << 22 | (h1 & 0x3FF) << 12 | (h2 & 0x7FF) << 1
    if s:
        off -= 1 << 25
    return off


def install(img, report, base_addr):
    import rh_fw
    BASE = rh_fw.APP_BASE
    ph = {thumb.OUT_BASE + 4 * i: k for k, i in thumb.OUT_REG.items()}
    sites = {}
    for o in range(0, len(img) - 4, 2):                                   # the calls at placeholders (in the final image: trials left none)
        off = _bl_at(img, o)
        if off is not None and BASE + o + 4 + off in ph:
            sites.setdefault(BASE + o + 4 + off, []).append(o)
    keys = sorted(sites)
    saved, thumb.OUTLINE = thumb.OUTLINE, None                            # the helpers themselves: plain
    try:
        a = Asm(base_addr)
        for n, t in enumerate(keys):
            a.label(f"o_{n}")
            helper(a, ph[t])
        code, labels = a.assemble()
    finally:
        thumb.OUTLINE = saved
    img += bytes([0xFF]) * (base_addr - BASE - len(img)) + code
    while len(img) % 4:
        img += bytes([0xFF])
    for n, t in enumerate(keys):
        for o in sites[t]:
            img[o:o + 4] = bl(BASE + o, labels[f"o_{n}"])
    left = [hex(BASE + o) for o in range(0, len(img) - 4, 2)
            if (lambda off: off is not None and thumb.OUT_BASE <= BASE + o + 4 + off < thumb.OUT_BASE + 4 * max(1, len(thumb.OUT_REG)))(_bl_at(img, o))]
    assert not left, f"outline: calls left at placeholders {left[:8]}"
    # the dropped compares: every site still calls a function that returns Z = (r0 == 0)
    memo, zs, bad, gone = {}, 0, [], 0
    for blk, lst in thumb.ZSITES.items():
        for s in lst:
            o = s - BASE
            off = _bl_at(img, o) if 0 <= o < len(img) - 4 else None
            if off is None:
                gone += 1                                                 # (a trial's block that was assembled elsewhere in the end)
                continue
            zs += 1
            t = s + 4 + off
            if not zcheck(img, t, BASE, memo):
                bad.append(f"{s:#x} -> {t:#x}")
    if bad:
        raise SystemExit("outline: dropped compares before calls that do not return Z = (r0 == 0): " + ", ".join(bad[:8]))
    per = {}
    for t in keys:
        k = ph[t]
        nm = k[0] if isinstance(k[0], str) else hex(k[0])
        per[f"{nm} {k[1:]}"] = len(sites[t])
    helper_b = len(code)
    report["outline"] = dict(helpers=len(keys), helper_bytes=helper_b, sites=sum(len(v) for v in sites.values()), zdrop=zs,
                             zverified=sorted(hex(t) for t, v in memo.items() if v), stale=gone, keys=per)
    return labels, code
