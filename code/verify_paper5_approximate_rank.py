#!/usr/bin/env python3
"""
Q-ATG Phase 3 (Paper V) — Pure-Exact Zero-Dependency Verification Certificate
Exact Characterization of Exponential Approximate Stabilizer Rank for Bounded-Arity
Product States and Weighted Lower Bounds for Continuum Many-Body Quenches.

Design and verification guardrails:
  - Python 3.10+ standard library ONLY (zero third-party packages).
  - Exact int / Fraction / cyclotomic-ring arithmetic throughout (zero float, complex, Decimal).
  - Refuses execution under python -O (if not __debug__: raise RuntimeError).
  - Static AST syntax/import guardrail plus evaluator-bound exact input-set & coverage locks.
"""

from __future__ import annotations

import ast
from fractions import Fraction
from itertools import product
from math import comb
from pathlib import Path

if not __debug__:
    raise RuntimeError("verify_paper5_approximate_rank.py must NOT run with -O (assertions required).")


# ---------------------------------------------------------------------------
# Exact Cyclotomic Ring Q[zeta_m] (m in {4, 8, 16}, power-of-two cyclotomic:
# zeta_m^(m/2) = -1, basis 1, zeta, ..., zeta^(d-1) with d = m // 2)
# ---------------------------------------------------------------------------
class Cyc:
    __slots__ = ("d", "c")

    def __init__(self, d: int, coeffs: tuple[Fraction, ...]) -> None:
        assert d in (2, 4, 8)
        assert len(coeffs) == d
        assert all(isinstance(x, Fraction) for x in coeffs)
        self.d = d
        self.c = coeffs

    @classmethod
    def zero(cls, d: int) -> "Cyc":
        return cls(d, (Fraction(0),) * d)

    @classmethod
    def scalar(cls, d: int, val: int | Fraction) -> "Cyc":
        f = val if isinstance(val, Fraction) else Fraction(val)
        return cls(d, (f,) + (Fraction(0),) * (d - 1))

    @classmethod
    def zeta_pow(cls, d: int, k: int) -> "Cyc":
        mod = 2 * d
        r = k % mod
        sign = Fraction(1)
        if r >= d:
            r -= d
            sign = Fraction(-1)
        lst = [Fraction(0)] * d
        lst[r] = sign
        return cls(d, tuple(lst))

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Cyc):
            return False
        return self.d == other.d and self.c == other.c

    def __hash__(self) -> int:
        return hash((self.d, self.c))

    def __add__(self, other: "Cyc") -> "Cyc":
        assert self.d == other.d
        return Cyc(self.d, tuple(a + b for a, b in zip(self.c, other.c)))

    def __neg__(self) -> "Cyc":
        return Cyc(self.d, tuple(-a for a in self.c))

    def __mul__(self, other: "Cyc") -> "Cyc":
        assert self.d == other.d
        d = self.d
        res = [Fraction(0)] * d
        for i, ai in enumerate(self.c):
            if ai == 0:
                continue
            for j, bj in enumerate(other.c):
                if bj == 0:
                    continue
                k = i + j
                if k < d:
                    res[k] += ai * bj
                else:
                    res[k - d] -= ai * bj
        return Cyc(d, tuple(res))

    def scale(self, f: int | Fraction) -> "Cyc":
        q = f if isinstance(f, Fraction) else Fraction(f)
        return Cyc(self.d, tuple(a * q for a in self.c))

    def conj(self) -> "Cyc":
        # conj(zeta^k) = zeta^(-k) = -zeta^(d-k) for k = 1..d-1
        d = self.d
        res = [self.c[0]] + [Fraction(0)] * (d - 1)
        for k in range(1, d):
            res[d - k] -= self.c[k]
        return Cyc(d, tuple(res))

    def is_zero(self) -> bool:
        return all(x == 0 for x in self.c)

    def real_scalar(self) -> Fraction:
        assert all(self.c[k] == 0 for k in range(1, self.d))
        return self.c[0]


# ---------------------------------------------------------------------------
# Exact Integer Polynomial Helpers
# ---------------------------------------------------------------------------
def poly_mul(a: list[int], b: list[int]) -> list[int]:
    res = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        for j, bj in enumerate(b):
            res[i + j] += ai * bj
    return res


def poly_sub(a: list[int], b: list[int]) -> list[int]:
    n = max(len(a), len(b))
    return [(a[i] if i < len(a) else 0) - (b[i] if i < len(b) else 0) for i in range(n)]


def poly_deriv(a: list[int]) -> list[int]:
    return [i * a[i] for i in range(1, len(a))]


def poly_trim(a: list[int]) -> list[int]:
    out = list(a)
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out


# ---------------------------------------------------------------------------
# 1. Static AST Guardrail: stdlib whitelist, no float/complex/Decimal literals,
#    no bare constant-int true-division or negative/out-of-budget constant exponents
# ---------------------------------------------------------------------------
_CONST_UNARY_OPS = (ast.UAdd, ast.USub, ast.Invert)
_CONST_BINARY_OPS = (
    ast.Add,
    ast.Sub,
    ast.Mult,
    ast.FloorDiv,
    ast.Mod,
    ast.LShift,
    ast.RShift,
    ast.BitOr,
    ast.BitAnd,
    ast.BitXor,
    ast.Pow,
)


def _is_const_int_syntax(node: ast.AST) -> bool:
    if isinstance(node, ast.Constant) and type(node.value) in (int, bool):
        return True
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, _CONST_UNARY_OPS):
        return _is_const_int_syntax(node.operand)
    if isinstance(node, ast.BinOp) and isinstance(node.op, _CONST_BINARY_OPS):
        return _is_const_int_syntax(node.left) and _is_const_int_syntax(node.right)
    return False


def _eval_const_int_bounded(node: ast.AST) -> tuple[bool, int]:
    """Evaluate a syntactically constant integer AST node within safe bounds.

    Returns (True, value) on success, or (False, 0) if any subexpression exceeds
    the evaluation budget (shift/power operand outside [0, 64], division/mod by
    zero, or intermediate bit-length > 1024). Callers treat (False, 0) as rejected.
    """
    if isinstance(node, ast.Constant) and type(node.value) in (int, bool):
        val_i = int(node.value)
        return (True, val_i) if val_i.bit_length() <= 1024 else (False, 0)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, _CONST_UNARY_OPS):
        ok, val = _eval_const_int_bounded(node.operand)
        if not ok:
            return (False, 0)
        if isinstance(node.op, ast.UAdd):
            res = val
        elif isinstance(node.op, ast.USub):
            res = -val
        else:
            res = ~val
        return (True, res) if res.bit_length() <= 1024 else (False, 0)
    if isinstance(node, ast.BinOp) and isinstance(node.op, _CONST_BINARY_OPS):
        ok_l, lv = _eval_const_int_bounded(node.left)
        ok_r, rv = _eval_const_int_bounded(node.right)
        if not (ok_l and ok_r):
            return (False, 0)
        if isinstance(node.op, ast.Add):
            res = lv + rv
        elif isinstance(node.op, ast.Sub):
            res = lv - rv
        elif isinstance(node.op, ast.Mult):
            res = lv * rv
        elif isinstance(node.op, ast.FloorDiv):
            if rv == 0:
                return (False, 0)
            res = lv // rv
        elif isinstance(node.op, ast.Mod):
            if rv == 0:
                return (False, 0)
            res = lv % rv
        elif isinstance(node.op, ast.LShift):
            if not (0 <= rv <= 64) or (lv != 0 and lv.bit_length() + rv > 1024):
                return (False, 0)
            res = lv << rv
        elif isinstance(node.op, ast.RShift):
            if not (0 <= rv <= 64):
                return (False, 0)
            res = lv >> rv
        elif isinstance(node.op, ast.BitOr):
            res = lv | rv
        elif isinstance(node.op, ast.BitAnd):
            res = lv & rv
        elif isinstance(node.op, ast.BitXor):
            res = lv ^ rv
        else:  # ast.Pow
            if not (0 <= rv <= 64):
                return (False, 0)
            if abs(lv) > 1 and lv.bit_length() * rv > 1024:
                return (False, 0)
            res = lv ** rv
        return (True, res) if res.bit_length() <= 1024 else (False, 0)
    return (False, 0)


def audit_ast_purity(audit_log: set[str]) -> None:
    src = Path(__file__).read_text(encoding="utf-8")
    tree = ast.parse(src, filename=__file__)
    allowed_imports = {"__future__", "ast", "fractions", "itertools", "math", "pathlib"}
    allowed_math = {"comb"}
    forbidden_names = {"float", "complex", "Decimal", "numpy", "scipy", "sympy", "mpmath"}
    assert_count = 0

    for node in ast.walk(tree):
        if isinstance(node, ast.Assert):
            assert_count += 1
        elif isinstance(node, ast.Import):
            for alias in node.names:
                assert alias.name in allowed_imports, f"Disallowed import: {alias.name}"
        elif isinstance(node, ast.ImportFrom):
            assert node.module in allowed_imports, f"Disallowed import-from: {node.module}"
            if node.module == "math":
                for alias in node.names:
                    assert alias.name in allowed_math, f"Disallowed math symbol: {alias.name}"
        elif isinstance(node, ast.Constant):
            assert type(node.value).__name__ not in {"float", "complex"}, (
                f"Float/complex literal: {node.value!r}"
            )
        elif isinstance(node, ast.Name):
            assert node.id not in forbidden_names, f"Forbidden name referenced: {node.id}"
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            both_const_int = _is_const_int_syntax(node.left) and _is_const_int_syntax(node.right)
            assert not both_const_int, "Constant integer true-division expression disallowed (use Fraction)"
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow):
            if _is_const_int_syntax(node.right):
                ok_exp, exp_val = _eval_const_int_bounded(node.right)
                assert ok_exp and exp_val >= 0, (
                    "Negative or out-of-budget constant integer exponent disallowed (use Fraction)"
                )

    assert assert_count >= 255, f"Unexpectedly low assertion count: {assert_count}"
    audit_log.add("ast_purity")


# ---------------------------------------------------------------------------
# 2. Proper Octahedral Group O_24, C_T = H S^dag H, Concavity & Pure Ceiling
# ---------------------------------------------------------------------------
def mat3_mul(a: tuple[tuple[int, ...], ...], b: tuple[tuple[int, ...], ...]) -> tuple[tuple[int, ...], ...]:
    return tuple(
        tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3))
        for i in range(3)
    )


def mat3_det(m: tuple[tuple[int, ...], ...]) -> int:
    return (
        m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
        - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
        + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
    )


def mat3_vec(m: tuple[tuple[int, ...], ...], v: tuple[int, int, int]) -> tuple[int, int, int]:
    return (
        m[0][0] * v[0] + m[0][1] * v[1] + m[0][2] * v[2],
        m[1][0] * v[0] + m[1][1] * v[1] + m[1][2] * v[2],
        m[2][0] * v[0] + m[2][1] * v[1] + m[2][2] * v[2],
    )


def certify_octahedral_and_concavity(audit_log: set[str]) -> None:
    # Exact Bloch-sphere action of H (X<->Z, Y->-Y) and S (X->Y, Y->-X, Z->Z)
    H_bloch = ((0, 0, 1), (0, -1, 0), (1, 0, 0))
    S_bloch = ((0, -1, 0), (1, 0, 0), (0, 0, 1))
    Sdag_bloch = ((0, 1, 0), (-1, 0, 0), (0, 0, 1))
    I_bloch = ((1, 0, 0), (0, 1, 0), (0, 0, 1))

    assert mat3_mul(H_bloch, H_bloch) == I_bloch
    assert mat3_mul(S_bloch, Sdag_bloch) == I_bloch
    assert mat3_det(H_bloch) == 1 and mat3_det(S_bloch) == 1

    # Generate full proper octahedral group O_24 = <H, S>
    group = {I_bloch}
    frontier = [I_bloch]
    while frontier:
        cur = frontier.pop()
        for g in (H_bloch, S_bloch):
            nxt = mat3_mul(g, cur)
            if nxt not in group:
                group.add(nxt)
                frontier.append(nxt)
    assert len(group) == 24

    # Verify every element is proper orthogonal and transitively covers all 24 ordered orthogonal signed axes
    axes = (
        (1, 0, 0), (-1, 0, 0),
        (0, 1, 0), (0, -1, 0),
        (0, 0, 1), (0, 0, -1),
    )
    ordered_orth_pairs = {
        (u, v) for u in axes for v in axes
        if sum(ui * vi for ui, vi in zip(u, v)) == 0
    }
    assert len(ordered_orth_pairs) == 24

    mapped_pairs = set()
    for R in group:
        assert mat3_det(R) == 1
        RT = tuple(tuple(R[j][i] for j in range(3)) for i in range(3))
        assert mat3_mul(RT, R) == I_bloch
        # Preimage of (+x, +z) under R is (R^T e_x, R^T e_z)
        mapped_pairs.add((mat3_vec(RT, (1, 0, 0)), mat3_vec(RT, (0, 0, 1))))
    assert mapped_pairs == ordered_orth_pairs

    # Verify C_T = H S^dag H maps X->X, Z->Y, Y->-Z (hence (1,0,1)/sqrt(2) -> (1,1,0)/sqrt(2) = |T>)
    CT_bloch = mat3_mul(H_bloch, mat3_mul(Sdag_bloch, H_bloch))
    assert mat3_vec(CT_bloch, (1, 0, 0)) == (1, 0, 0)
    assert mat3_vec(CT_bloch, (0, 0, 1)) == (0, 1, 0)
    assert mat3_vec(CT_bloch, (0, 1, 0)) == (0, 0, -1)
    assert mat3_vec(CT_bloch, (1, 0, 1)) == (1, 1, 0)

    # Exact integer concavity endpoint check for eta >= 1/32 (A in [1/sqrt(3), 15/16]):
    # g(A) = A + sqrt((1-A^2)/2) is concave on [1/sqrt(3), 15/16]; at A = 15/16:
    # g(15/16) = (30 + sqrt(62))/32 > 37/32 > 2/sqrt(3) = g(1/sqrt(3))
    assert 7 * 7 == 49 and 49 < 62
    assert 3 * ((30 + 7) ** 2) == 4107
    assert 4107 > 64 * 64 and 64 * 64 == 4096
    # Therefore x = (A+B)/2 >= 1/sqrt(3), and u = (1 - sqrt(2) x)/2 <= (1 - sqrt(2/3))/2 < 92/1000:
    # Check 1 - 2*(92/1000) = 816/1000 < sqrt(2/3) <=> 3 * 816^2 < 2 * 1000^2
    assert 3 * (816 ** 2) == 1997568
    assert 1997568 < 2 * (1000 ** 2)
    # Also verify 91/1000 would be too tight: 1 - 2*(91/1000) = 818/1000, 3 * 818^2 = 2007372 > 2000000
    assert 3 * (818 ** 2) == 2007372 and 2007372 > 2 * (1000 ** 2)

    # Pure single-qubit ceiling: 1 - 2*eta >= 1/sqrt(3) > 1/2 => eta < 1/4 => h(eta) = eta(1+eta) < 5/16 < 1/3
    assert Fraction(1, 2) ** 2 < Fraction(1, 3)
    assert Fraction(1, 4) * (1 + Fraction(1, 4)) == Fraction(5, 16)
    assert Fraction(5, 16) < Fraction(1, 3)

    audit_log.add("octahedral_and_concavity")


# ---------------------------------------------------------------------------
# 3. Bravyi-Kitaev 15-to-1 Exact Combinatorics, Monotonicity & 3*d_* > 2^-23 = d_0
#    + Pure Steane [[7,1,3]] Exact Combinatorics (for Mixed-State Remark)
# ---------------------------------------------------------------------------
def bk15_eval(
    u: Fraction, audit_log: set[str], tag: str, seen_u: set[Fraction] | None = None
) -> tuple[Fraction, Fraction]:
    assert isinstance(u, Fraction) and Fraction(0) <= u <= Fraction(1, 2)
    s = 1 - 2 * u
    p_acc = (1 + 15 * (s ** 8)) / 16
    p_bad = (1 - 15 * (s ** 7) + 15 * (s ** 8) - (s ** 15)) / 32
    u_out = p_bad / p_acc
    assert Fraction(1, 16) <= p_acc <= Fraction(1)
    assert Fraction(0) <= u_out <= Fraction(1, 2)
    if seen_u is not None:
        seen_u.add(u)
    audit_log.add(f"bk15_eval:{tag}")
    return p_acc, u_out


def certify_bk15_and_steane(audit_log: set[str]) -> None:
    # --- 3A. Exact [[15,1,3]] shortened RM(1,4) simplex code C_X and all 2^15 error strings ---
    gens = []
    for bit in range(4):
        g = 0
        for idx in range(1, 16):
            if (idx >> bit) & 1:
                g |= 1 << (idx - 1)
        gens.append(g)

    cx = []
    for mask in range(16):
        w = 0
        for b in range(4):
            if (mask >> b) & 1:
                w ^= gens[b]
        cx.append(w)
    assert len(set(cx)) == 16
    assert sorted(w.bit_count() for w in cx) == [0] + [8] * 15

    # Transversal T^15 congruences on |bar 0> (C_X) and |bar 1> (1 + C_X)
    all1 = (1 << 15) - 1
    assert all((w.bit_count() % 8) == 0 for w in cx)
    assert all(((all1 ^ w).bit_count() % 8) == 7 for w in cx)
    # Pairwise intersections of C_X are even (hence C_X subset C_{Z,even} = C_X^perp cap even)
    for u in cx:
        for v in cx:
            assert ((u & v).bit_count() % 2) == 0

    # Exhaustive 32,768-vector classification of F_2^15
    good_by_w = [0] * 16
    bad_by_w = [0] * 16
    syndrome_counts = [0] * 16
    for e in range(1 << 15):
        syn = 0
        for r, g in enumerate(gens):
            if ((e & g).bit_count() & 1) == 1:
                syn |= 1 << r
        syndrome_counts[syn] += 1
        if syn == 0:
            wt = e.bit_count()
            if (wt & 1) == 0:
                good_by_w[wt] += 1
            else:
                bad_by_w[wt] += 1

    assert syndrome_counts == [2048] * 16
    assert good_by_w == [1, 0, 0, 0, 105, 0, 280, 0, 435, 0, 168, 0, 35, 0, 0, 0]
    assert bad_by_w == [0, 0, 0, 35, 0, 168, 0, 435, 0, 280, 0, 105, 0, 0, 0, 1]
    assert sum(good_by_w) == 1024 and sum(bad_by_w) == 1024

    # Exact polynomial identity verification at 16 distinct rational points (deg <= 15)
    interp_u_seen: set[Fraction] = set()
    for num in range(16):
        u = Fraction(num, 31)
        p_good_enum = sum(good_by_w[w] * ((1 - u) ** (15 - w)) * (u ** w) for w in range(16))
        p_bad_enum = sum(bad_by_w[w] * ((1 - u) ** (15 - w)) * (u ** w) for w in range(16))
        p_acc, u_out = bk15_eval(u, audit_log, f"interp_{num}", seen_u=interp_u_seen)
        assert p_good_enum + p_bad_enum == p_acc
        assert p_bad_enum == p_acc * u_out
    assert interp_u_seen == {Fraction(num, 31) for num in range(16)}

    # --- 3B. Exact 8-case T-teleportation operator identity in Q[zeta_8] ---
    # With unnormalized |T_raw> = |0> + zeta_8 |1>, verify:
    #   (S^s x <s|) CNOT_{a->r} (|x>_a x Z^e |T_raw>_r) == ((-1)^e zeta_8)^s Z^e T |x>_a
    # Compare circuit-computed LHS against BOTH the independent zeta_8 exponent table AND the algebraic RHS
    # (no shared sign_e variable between LHS and expected table!).
    zeta8 = Cyc.zeta_pow(4, 1)
    i8 = Cyc.zeta_pow(4, 2)
    one8 = Cyc.scalar(4, 1)
    expected_zeta8_exp = {
        (0, 0, 0): 0,
        (0, 0, 1): 0,
        (0, 1, 0): 1,
        (0, 1, 1): 5,
        (1, 0, 0): 1,
        (1, 0, 1): 5,
        (1, 1, 0): 2,
        (1, 1, 1): 2,
    }
    tele_cases = set()
    for s in (0, 1):
        for x in (0, 1):
            for e in (0, 1):
                # Direct circuit evaluation on unnormalized |x> x (|0> + (-1)^e zeta_8 |1>):
                amp_t1 = Cyc.zeta_pow(4, 5 if e else 1)  # (-1)^e * zeta_8
                # CNOT_{a->r}: |x, r> -> |x, r ^ x>, so post-selecting <s| picks r = s ^ x
                r_pre = s ^ x
                amp_after_meas = one8 if r_pre == 0 else amp_t1
                # Apply S^s to |x>: factor i^(s*x)
                amp_lhs = amp_after_meas * (i8 if (s == 1 and x == 1) else one8)
                # Independent golden table check (kills shared-sign bugs!)
                amp_golden = Cyc.zeta_pow(4, expected_zeta8_exp[(s, x, e)])
                assert amp_lhs == amp_golden
                # Independent formula check ((-1)^(e*(s+x)) * zeta_8^(s+x))
                amp_formula = Cyc.zeta_pow(4, (s + x) + 4 * ((e * (s + x)) & 1))
                assert amp_lhs == amp_formula
                tele_cases.add((s, x, e))
    assert tele_cases == set(expected_zeta8_exp.keys())

    # --- 3C. One-line perfect-square monotonicity of BK-15 u_out(s) ---
    # N(s) = 1 - 15 s^7 + 15 s^8 - s^15, D(s) = 1 + 15 s^8
    # Prove N'(s) D(s) - N(s) D'(s) == -105 s^6 (1 - s^8)^2 identically in Z[s]
    N_poly = [0] * 16
    N_poly[0], N_poly[7], N_poly[8], N_poly[15] = 1, -15, 15, -1
    D_poly = [0] * 9
    D_poly[0], D_poly[8] = 1, 15
    deriv_num = poly_trim(poly_sub(poly_mul(poly_deriv(N_poly), D_poly), poly_mul(N_poly, poly_deriv(D_poly))))
    expected = [0] * 23
    expected[6], expected[14], expected[22] = -105, 210, -105
    assert deriv_num == expected
    s6 = [0] * 6 + [-105]
    one_minus_s8 = [1] + [0] * 7 + [-1]
    assert deriv_num == poly_mul(s6, poly_mul(one_minus_s8, one_minus_s8))

    # --- 3D. Exact 3-Round BK-15 Checkpoints and Base Gap 3*d_* > 2^-23 = d_0 ---
    u0 = Fraction(92, 1000)
    u1 = Fraction(365, 10000)
    u2 = Fraction(192, 100000)
    u3 = Fraction(25, 10 ** 8)
    assert u0 == Fraction(23, 250)
    assert u1 == Fraction(73, 2000)
    assert u2 == Fraction(6, 3125)
    assert u3 == Fraction(1, 4000000)

    p1, u1_act = bk15_eval(u0, audit_log, "round1")
    assert Fraction(24678, 100000) < p1 < Fraction(24679, 100000)
    assert Fraction(3643, 100000) < u1_act <= u1

    p2, u2_act = bk15_eval(u1, audit_log, "round2")
    assert Fraction(57372, 100000) < p2 < Fraction(57373, 100000)
    assert Fraction(191, 100000) < u2_act <= u2

    p3, u3_act = bk15_eval(u2, audit_log, "round3")
    assert Fraction(97158, 100000) < p3 < Fraction(97159, 100000)
    assert Fraction(24, 10 ** 8) < u3_act <= u3

    # Base level at u <= u3 = 2.5e-7:
    # 2*sqrt(u*(1-u)) < 2*sqrt(u3) = 1/1000 (exact: 4*u3*(1-u3) < 10^-6)
    assert 4 * u3 * (1 - u3) < Fraction(1, 1000) ** 2
    # Labib-Russo c_T = 0.003403 > 17/5000 = 0.0034:
    # Prove sharp bracket: 2^(lr_exp - 1) fails while 2^lr_exp succeeds for lr_exp = 17
    lr_num, lr_den, lr_exp = 749, 750, 17
    assert lr_num == 749 and lr_den == 750 and lr_exp == 17
    lhs_lr = (1001 * lr_den) ** 5000
    rhs_lr_base = (1000 * lr_num) ** 5000
    lr_q, lr_rem = divmod(lhs_lr, rhs_lr_base)
    assert lr_q.bit_length() == lr_exp and lr_rem > 0
    assert (1 << (lr_exp - 1)) <= lr_q < (1 << lr_exp)
    d_T = 1 - Fraction(lr_num, lr_den)
    assert d_T == Fraction(1, 750)
    assert Fraction(1, 751) < d_T < Fraction(1, 749)

    d_star = d_T * (p1 / 15) * (p2 / 15) * (p3 / 15)
    assert d_star * (15 ** 3) * 750 == p1 * p2 * p3
    assert Fraction(1, 2 ** 25) < d_star < Fraction(1, 2 ** 24)

    three_d_star = 3 * d_star
    assert three_d_star == d_star + d_star + d_star
    d0 = Fraction(1, 1 << 23)
    assert 8388608 * d0 == 1
    assert 8388608 * 3 * p1 * p2 * p3 > 750 * (15 ** 3)
    assert d0 < three_d_star < 2 * d0
    audit_log.add("bk15_d0_bound")

    # --- 3D'. Exact 5-qubit code symmetric-axis map f_5(x) = (10 x^3 - 6 x^5) / (1 + 15 x^4) ---
    # Check polynomial identity (10 x^3 - 6 x^5) - x (1 + 15 x^4) == x (7 x^2 - 1) (1 - 3 x^2)
    # and BOTH rational checkpoints x = 2/5 (expands) and x = 9/25 (contracts).
    f5_diff_lhs = [0, -1, 0, 10, 0, -21]
    f5_diff_rhs = poly_mul([0, 1], poly_mul([-1, 0, 7], [1, 0, -3]))
    assert f5_diff_lhs == f5_diff_rhs
    f5_expected = {
        (Fraction(2, 5), Fraction(1808, 4325), True),
        (Fraction(9, 25), Fraction(1050489, 3056500), False),
    }
    f5_seen: set[tuple[Fraction, Fraction, bool]] = set()
    for x5, exp_y5, expands in (
        (Fraction(2, 5), Fraction(1808, 4325), True),
        (Fraction(9, 25), Fraction(1050489, 3056500), False),
    ):
        y5 = (10 * (x5 ** 3) - 6 * (x5 ** 5)) / (1 + 15 * (x5 ** 4))
        assert y5 == exp_y5
        assert (y5 > x5) == expands
        f5_seen.add((x5, y5, y5 > x5))
    assert f5_seen == f5_expected
    audit_log.add("code5_checkpoints")

    # --- 3E. Pure Steane [[7,1,3]] Exact Combinatorics (for Mixed-State Remark A+B > 1) ---
    steane_gens = [0, 0, 0]
    for col in range(1, 8):
        for r in range(3):
            if (col >> r) & 1:
                steane_gens[r] |= 1 << (col - 1)
    simplex = []
    for m in range(8):
        w = 0
        for r in range(3):
            if (m >> r) & 1:
                w ^= steane_gens[r]
        simplex.append(w)
    assert len(set(simplex)) == 8
    assert sorted(w.bit_count() for w in simplex) == [0] + [4] * 7

    # Exact Pauli moment sums on rho(x)^7 = ((I + xX + xZ)/2)^7 for x != 0:
    # For each (u, v) in simplex x simplex:
    #   I-part:   Tr(X^u Z^v rho^7)             = 0 iff (u & v) != 0,         else x^(|u| + |v|)
    #   X_L-part: Tr(X^(all7^u) Z^v rho^7)      = 0 iff ((all7^u) & v) != 0,  else x^(|all7^u| + |v|)
    #   Y_L-part: Tr(X^(all7^u) Z^(all7^v) rho^7) = 0 iff ((all7^u) & (all7^v)) != 0 (for x != 0)
    all7 = (1 << 7) - 1
    c_p = [0] * 8
    c_xl = [0] * 8
    c_zl = [0] * 8
    y_nonzero = 0
    steane_pairs = 0
    for u in simplex:
        for v in simplex:
            steane_pairs += 1
            if (u & v) == 0:
                c_p[u.bit_count() + v.bit_count()] += 1
            u_bar = all7 ^ u
            v_bar = all7 ^ v
            if (u_bar & v) == 0:
                c_xl[u_bar.bit_count() + v.bit_count()] += 1
            if (u & v_bar) == 0:
                c_zl[u.bit_count() + v_bar.bit_count()] += 1
            if (u_bar & v_bar) == 0:
                y_nonzero += 1
    assert steane_pairs == 64
    assert c_p == [1, 0, 0, 0, 14, 0, 0, 0]
    assert c_xl == [0, 0, 0, 7, 0, 0, 0, 8]
    assert c_zl == [0, 0, 0, 7, 0, 0, 0, 8]
    assert y_nonzero == 0  # exact Y_L = 0!

    # Exact polynomial factorizations in t = x^2:
    lhs1 = [-1, 7, -14, 8]
    rhs1 = poly_mul(poly_mul([1, -2], [-1, 4]), [1, -1])
    assert lhs1 == rhs1

    D_t = [1, 0, 14]
    D_t2 = poly_mul(D_t, D_t)
    num_sq = [0, 0, 0] + poly_mul([7, 0, 8], [7, 0, 8])
    lhs2 = poly_sub(D_t2, [2 * v for v in num_sq])
    cof2 = [1, 2, 32, -34, 128, 32, 64]
    assert lhs2 == poly_mul([1, -2], cof2)
    assert 34 * 34 - 4 * 32 * 128 == -15228

    assert (-2) ** 2 - 4 * 16 * 1 == -60
    N_s = [0, 0, 0, 7, 0, 0, 0, 8]
    D_s = [1, 0, 0, 0, 14]
    f_prime_num = poly_trim(poly_sub(poly_mul(poly_deriv(N_s), D_s), poly_mul(N_s, poly_deriv(D_s))))
    assert f_prime_num == [0, 0, 21, 0, 0, 0, -42, 0, 0, 0, 336]
    f_prime_at_half = Fraction(21, 2) * (16 * Fraction(1, 16) - 2 * Fraction(1, 4) + 1) / ((1 + Fraction(14, 4)) ** 2)
    assert f_prime_at_half == Fraction(7, 9)
    audit_log.add("steane_713")

    audit_log.add("bk15_and_steane")


# ---------------------------------------------------------------------------
# 4. Weak-Magic 2-Copy XxX Bell Amplification & h(u)=u(1+u) Exact Verification
# ---------------------------------------------------------------------------
def xx_bell_eval(
    a: Fraction,
    br: Fraction,
    bi: Fraction,
    seen_states: set[tuple[Fraction, Fraction, Fraction]],
    audit_log: set[str],
    key: str,
) -> tuple[Fraction, Fraction, Fraction]:
    # Exact unnormalized Bell-decoded amplitudes for |psi> = a|0> + (br + i*bi)|1>, a^2 + br^2 + bi^2 = 1
    assert a * a + br * br + bi * bi == 1
    assert a > 0
    eta = br * br + bi * bi
    assert Fraction(0) < eta < Fraction(1, 32)

    # U_Bell = SWAP (H x I) CNOT_{0->1} applied to Pi_XX (|psi> x |psi>):
    # Unnormalized output on qubit 0 (with qubit 1 deterministically |0>):
    #   alpha_tilde = (a^2 + b^2)/sqrt(2), beta_tilde = 2*a*b/sqrt(2)
    ar_t = a * a + br * br - bi * bi
    ai_t = 2 * br * bi
    br_t = 2 * a * br
    bi_t = 2 * a * bi
    p = (ar_t * ar_t + ai_t * ai_t + br_t * br_t + bi_t * bi_t) / 2
    exp_x = 2 * a * br
    assert 2 * p == 1 + exp_x * exp_x
    assert Fraction(1, 2) <= p <= Fraction(1, 2) + 2 * eta * (1 - eta)
    assert p < Fraction(9, 16) and p < 1

    # Candidate infidelity z = 2*eta*(1-eta)/p < 1/8 => r_z' = 1 - 2*z > 3/4 => |0> is unique closest stabilizer
    z_cand = (br_t * br_t + bi_t * bi_t) / (2 * p)
    assert z_cand == 2 * eta * (1 - eta) / p
    assert Fraction(31, 9) * eta < z_cand <= 4 * eta * (1 - eta)
    assert z_cand < 4 * eta and z_cand < Fraction(1, 8)
    rz_p = 1 - 2 * z_cand
    assert rz_p + 2 * z_cand == 1
    assert Fraction(3, 4) < rz_p < 1
    assert rz_p * rz_p > 1 - rz_p * rz_p

    # Exact quadratic induction identity & strict positivity:
    # (p/2)*h(z_cand) - h(eta) == eta * (z_cand * (1 - eta) - 2*eta) > eta^2 * (1 - 3*eta) > 0
    h_old = eta * (1 + eta)
    h_new = z_cand * (1 + z_cand)
    assert h_old == eta + eta * eta
    assert h_new == z_cand + z_cand * z_cand
    diff = (p / 2) * h_new - h_old
    assert diff == eta * (z_cand * (1 - eta) - 2 * eta)
    assert diff > eta * eta * (1 - 3 * eta)
    assert eta * eta * (1 - 3 * eta) > 0

    seen_states.add((a, br, bi))
    audit_log.add(f"xx_bell:{key}")
    return p, eta, z_cand


def build_weak_magic_grid() -> list[tuple[Fraction, Fraction]]:
    seen: set[tuple[Fraction, Fraction]] = set()
    pts: list[tuple[Fraction, Fraction]] = []
    for denom in (15, 25, 40, 80, 200):
        for iu in range(-4, 5):
            for iv in range(-4, 5):
                if iu == 0 and iv == 0:
                    continue
                u = Fraction(iu, denom)
                v = Fraction(iv, denom)
                if (u, v) in seen:
                    continue
                r2 = u * u + v * v
                if 4 * r2 * 32 >= (1 + r2) ** 2:
                    continue
                seen.add((u, v))
                pts.append((u, v))
    return pts


def certify_weak_magic_xx(audit_log: set[str]) -> None:
    # 1) Exact 4x4 matrix verification of U_Bell = SWAP (H x I) CNOT_{0->1} on |Phi+> and |Psi+>
    CNOT = (
        (1, 0, 0, 0),
        (0, 1, 0, 0),
        (0, 0, 0, 1),
        (0, 0, 1, 0),
    )
    H_x_I_s2 = (
        (1, 0, 1, 0),
        (0, 1, 0, 1),
        (1, 0, -1, 0),
        (0, 1, 0, -1),
    )
    SWAP = (
        (1, 0, 0, 0),
        (0, 0, 1, 0),
        (0, 1, 0, 0),
        (0, 0, 0, 1),
    )

    def m4_mul(A, B):
        return tuple(tuple(sum(A[i][k] * B[k][j] for k in range(4)) for j in range(4)) for i in range(4))

    def m4_vec(A, v):
        return tuple(sum(A[i][j] * v[j] for j in range(4)) for i in range(4))

    U_bell_s2 = m4_mul(SWAP, m4_mul(H_x_I_s2, CNOT))
    U_bell_s2_T = tuple(tuple(U_bell_s2[j][i] for j in range(4)) for i in range(4))
    assert m4_mul(U_bell_s2_T, U_bell_s2) == tuple(tuple(2 if i == j else 0 for j in range(4)) for i in range(4))
    assert m4_vec(U_bell_s2, (1, 0, 0, 1)) == (2, 0, 0, 0)
    assert m4_vec(U_bell_s2, (0, 1, 1, 0)) == (0, 0, 2, 0)

    # 2) Deduplicated rational stereographic grid of 188 distinct (u, v) points with eta in (0, 1/32)
    pts = build_weak_magic_grid()
    assert len(pts) == 188, f"Unexpected deduplicated xx_bell grid size: {len(pts)}"
    expected_states: set[tuple[Fraction, Fraction, Fraction]] = set()
    seen_states: set[tuple[Fraction, Fraction, Fraction]] = set()
    for u, v in pts:
        r2 = u * u + v * v
        a = (1 - r2) / (1 + r2)
        br = (2 * u) / (1 + r2)
        bi = (2 * v) / (1 + r2)
        expected_states.add((a, br, bi))
        key = f"{u.numerator}/{u.denominator},{v.numerator}/{v.denominator}"
        xx_bell_eval(a, br, bi, seen_states, audit_log, key)
    assert len(expected_states) == 188
    assert seen_states == expected_states
    audit_log.add("weak_magic_xx")


# ---------------------------------------------------------------------------
# 5. Hypergraph Alternating-Cube Invariant, r=4 pi/8 Counterexample,
#    K_{2k} Exact Rank <= 4, and N=8 Rotated-Cluster Alternating Cut
# ---------------------------------------------------------------------------
def f2_rank(rows: list[int], ncols: int) -> int:
    basis: dict[int, int] = {}
    for row in rows:
        cur = row
        for col in range(ncols):
            if (cur >> col) & 1:
                if col in basis:
                    cur ^= basis[col]
                else:
                    basis[col] = cur
                    break
    return len(basis)


def certify_hypergraph_and_counterexamples(audit_log: set[str]) -> None:
    # --- 5A. Exhaustive Z[i] verification: ALL 512 distinct full-support 3-qubit stabilizer rays have Phi(s) = 1 ---
    i4 = Cyc.zeta_pow(2, 1)  # i in Q[zeta_4] = Q[i]
    one4 = Cyc.scalar(2, 1)
    minus1_4 = Cyc.scalar(2, -1)
    # Single shared alternating phase product evaluator used on BOTH all 512 positive 3-qubit
    # stabilizer rays and the 3-qubit non-stabilizer negative control below.
    def eval_alternating_phi(amps: tuple[Cyc, ...]) -> tuple[Cyc, int, int]:
        val = one4
        ev_c = 0
        od_c = 0
        for idx_a, amp_a in enumerate(amps):
            if (idx_a.bit_count() & 1) == 0:
                val = val * amp_a
                ev_c += 1
            else:
                val = val * amp_a.conj()
                od_c += 1
        return val, ev_c, od_c

    unit4_to_exp = {
        (Fraction(1), Fraction(0)): 0,
        (Fraction(0), Fraction(1)): 1,
        (Fraction(-1), Fraction(0)): 2,
        (Fraction(0), Fraction(-1)): 3,
    }
    unique_rays: set[tuple[Cyc, ...]] = set()
    even_mul_total = 0
    odd_conj_total = 0
    last_amp_counts = {one4: 0, i4: 0, minus1_4: 0, i4.conj(): 0}
    for l0, l1, l2 in product((0, 1), repeat=3):
        for q01, q02, q12 in product((0, 1), repeat=3):
            for z0, z1, z2 in product((0, 1), repeat=3):
                ray: list[Cyc] = []
                idx_seen: set[int] = set()
                for x in range(8):
                    idx_seen.add(x)
                    x0, x1, x2 = (x >> 2) & 1, (x >> 1) & 1, x & 1
                    lin = l0 * x0 + l1 * x1 + l2 * x2
                    quad = (q01 * x0 * x1 + q02 * x0 * x2 + q12 * x1 * x2 + z0 * x0 + z1 * x1 + z2 * x2) & 1
                    sx = Cyc.zeta_pow(2, lin) * (minus1_4 if quad else one4)
                    ray.append(sx)
                    assert ((x.bit_count() & 1) == 0) == (((x0 + x1 + x2) & 1) == 0)
                ray_t = tuple(ray)
                assert len(ray_t) == 8 and idx_seen == set(range(8))
                assert ray_t[0] == one4
                # Independent stabilizer membership check directly from actual amplitude coordinates:
                # for normalized full-support phases i^{e_j} (e_0 = 0), stabilizer membership holds iff
                # all 3 second-order differences e_{a+b} - e_a - e_b are even mod 4 and the 3rd-order
                # alternating difference vanishes mod 4 (4^3 * 2^3 = 512 solutions total).
                exps_r = tuple(unit4_to_exp[amp.c] for amp in ray_t)
                assert exps_r[0] == 0
                assert ((exps_r[3] - exps_r[1] - exps_r[2]) & 1) == 0
                assert ((exps_r[5] - exps_r[1] - exps_r[4]) & 1) == 0
                assert ((exps_r[6] - exps_r[2] - exps_r[4]) & 1) == 0
                assert (
                    (exps_r[7] - exps_r[6] - exps_r[5] - exps_r[3] + exps_r[4] + exps_r[2] + exps_r[1]) & 3
                ) == 0
                prod_val, ev_c, od_c = eval_alternating_phi(ray_t)
                even_mul_total += ev_c
                odd_conj_total += od_c
                assert prod_val == one4 and ev_c == 4 and od_c == 4
                last_amp_counts[ray_t[7]] += 1
                unique_rays.add(ray_t)
    assert len(unique_rays) == 512
    assert even_mul_total == 2048 and odd_conj_total == 2048
    assert all(cnt == 128 for cnt in last_amp_counts.values())
    assert i4 * i4 == minus1_4
    audit_log.add("stab_rays_512")

    neg_ctrl_exps = (0, 1, 0, 3, 0, 0, 0, 0)
    assert len(neg_ctrl_exps) == 8 and neg_ctrl_exps == (0, 1, 0, 3, 0, 0, 0, 0)
    neg_amps = tuple(Cyc.zeta_pow(2, e_nc) for e_nc in neg_ctrl_exps)
    assert len(neg_amps) == 8 and tuple(a.c for a in neg_amps) == (
        (Fraction(1), Fraction(0)),
        (Fraction(0), Fraction(1)),
        (Fraction(1), Fraction(0)),
        (Fraction(0), Fraction(-1)),
        (Fraction(1), Fraction(0)),
        (Fraction(1), Fraction(0)),
        (Fraction(1), Fraction(0)),
        (Fraction(1), Fraction(0)),
    )
    assert neg_amps not in unique_rays
    ord_prod = one4
    for amp_nc in neg_amps:
        ord_prod = ord_prod * amp_nc
    alt_prod, neg_ev, neg_od = eval_alternating_phi(neg_amps)
    assert neg_ev == 4 and neg_od == 4
    assert ord_prod == one4 and alt_prod == minus1_4
    audit_log.add("nonstab_neg_control")

    # --- 5B. Exact Walsh alternating-cube cancellation for r = 3, 4, 5 ---
    walsh_seen: set[tuple[int, int]] = set()
    for r in (3, 4, 5):
        full_mask = (1 << r) - 1
        for mask in range(1 << r):
            total = 0
            for x in range(1 << r):
                alt = 1 if (x.bit_count() % 2 == 0) else -1
                chi = 1
                for j in range(r):
                    if (mask >> j) & 1:
                        chi *= 1 - 2 * ((x >> j) & 1)
                expected_chi = 1 if (((mask & x).bit_count() % 2) == 0) else -1
                assert chi == expected_chi and chi in (-1, 1)
                total += alt * chi
            if mask == full_mask:
                assert total == (1 << r)
            else:
                assert total == 0
            walsh_seen.add((r, mask))
        audit_log.add(f"walsh_r{r}")
    assert walsh_seen == {(r, m) for r in (3, 4, 5) for m in range(1 << r)}

    # --- 5C. Exact r = 3, 4, 5, 6 lattice counterexamples: H_r = (-1)^r (pi/2^(r-1)) prod_{j=1}^r (I - Z_j) ---
    # Check every eigenvalue / pi is an even integer (0 or (-1)^r * 2) AND top Z_1..Z_r Walsh coeff is +1/2^(r-1).
    for r in (3, 4, 5, 6):
        dim_r = 1 << r
        full_x = dim_r - 1
        rx_seen: set[int] = set()
        top_walsh_sum = Fraction(0)
        sign_r = 1 if (r % 2 == 0) else -1
        for x in range(dim_r):
            val_over_pi = Fraction(sign_r, 1 << (r - 1))
            z_prod = 1
            for j in range(r):
                zj = 1 - 2 * ((x >> j) & 1)
                val_over_pi *= (1 - zj)
                z_prod *= zj
            expected_z_prod = 1 if (x.bit_count() % 2 == 0) else -1
            assert z_prod == expected_z_prod
            if x == full_x:
                assert val_over_pi == Fraction(2 * sign_r, 1)
            else:
                assert val_over_pi == Fraction(0, 1)
            top_walsh_sum += val_over_pi * z_prod
            rx_seen.add(x)
        assert rx_seen == set(range(dim_r))
        assert top_walsh_sum / dim_r == Fraction(1, 1 << (r - 1))
        audit_log.add(f"hyp_lattice_r{r}")

    # --- 5D. Exact K_{2k} (N = 4, 6, 8, J = pi/8, h = 0) rank <= 4 in Q[zeta_16] ---
    # Target (unnormalized by 2^(N/2)): psi[x] = exp(-i (pi/8) sum_{u<v} z_u z_v) = zeta_16^(-sum_{u<v} z_u z_v).
    # Verify BOTH period-4 formula AND direct edge-by-edge sum on ALL 2^N basis states (no shared f_w!).
    for N in (4, 6, 8):
        f_w = {}
        for w in range(N + 1):
            zz_sum = ((N - 2 * w) ** 2 - N) // 2
            f_w[w] = Cyc.zeta_pow(8, -zz_sum)
            if w >= 4:
                assert f_w[w] == f_w[w - 4], f"Period-4 failure for K_{N} at w={w}"
        alphas = []
        for j in range(4):
            acc = Cyc.zero(8)
            for w in range(4):
                acc = acc + f_w[w] * Cyc.zeta_pow(8, -4 * j * w)
            alphas.append(acc.scale(Fraction(1, 4)))
        k_x_seen: set[int] = set()
        for x in range(1 << N):
            w = x.bit_count()
            # Direct edge-by-edge Ising sum independent of f_w:
            z_bits = [1 - 2 * ((x >> u) & 1) for u in range(N)]
            direct_zz = 0
            for u in range(N):
                for v in range(u + 1, N):
                    direct_zz += z_bits[u] * z_bits[v]
            target_direct = Cyc.zeta_pow(8, -direct_zz)
            assert target_direct == f_w[w]
            recon = Cyc.zero(8)
            for j in range(4):
                recon = recon + alphas[j] * Cyc.zeta_pow(8, 4 * j * w)
            assert recon == target_direct
            k_x_seen.add(x)
        assert k_x_seen == set(range(1 << N))
        audit_log.add(f"K_{N}_rank4")

    # --- 5E. Rotated-Cluster Ring: D=2 Periodic MPS Exact Contraction & Alternating Cut F2-Rank ---
    for l_half in range(2, 9):
        rows = []
        for i in range(l_half):
            row = (1 << i) | (1 << ((i + 1) % l_half))
            rows.append(row)
        rk = f2_rank(rows, l_half)
        assert rk == l_half - 1
        audit_log.add(f"alt_cut_N{2 * l_half}")
    # For N = 8 (l_half = 4): rank = 3 => 2^3 = 8 equal Schmidt weights (1/8), i.e., Schmidt coefficients 1/sqrt(8) => S = 3 bits.

    # Direct exact MPS contraction verification for N = 4, 6 at theta = pi/8 in Q[zeta_16]:
    # A^x_{ab} (scaled by sqrt(2)) = zeta_16^(-(-1)^x) * delta_{a,x} * (-1)^(x*b), x,a,b in {0,1}
    for N in (4, 6):
        A_mats = []
        for xbit in (0, 1):
            phase16 = Cyc.zeta_pow(8, -1 if xbit == 0 else 1)
            M = [[Cyc.zero(8), Cyc.zero(8)], [Cyc.zero(8), Cyc.zero(8)]]
            for a in (0, 1):
                for b in (0, 1):
                    if a == xbit:
                        sgn = Fraction(-1) if (xbit == 1 and b == 1) else Fraction(1)
                        M[a][b] = phase16.scale(sgn)
            A_mats.append(M)

        def m2_mul(P, Q):
            return [
                [P[0][0] * Q[0][0] + P[0][1] * Q[1][0], P[0][0] * Q[0][1] + P[0][1] * Q[1][1]],
                [P[1][0] * Q[0][0] + P[1][1] * Q[1][0], P[1][0] * Q[0][1] + P[1][1] * Q[1][1]],
            ]

        mps_bits_seen: set[tuple[int, ...]] = set()
        for x in range(1 << N):
            bits = [(x >> j) & 1 for j in range(N)]
            assert len(bits) == N and sum(bits[j] << j for j in range(N)) == x
            prod_m = A_mats[bits[0]]
            for j in range(1, N):
                prod_m = m2_mul(prod_m, A_mats[bits[j]])
            tr_val = prod_m[0][0] + prod_m[1][1]
            # Independently compute target amplitude directly from integer x (not sharing bits)
            rot_x = (x >> 1) | ((x & 1) << (N - 1))
            cz_par = (x & rot_x).bit_count() & 1
            z_sum = N - 2 * x.bit_count()
            tgt = Cyc.zeta_pow(8, -z_sum).scale(Fraction(-1) if cz_par else Fraction(1))
            assert tr_val == tgt
            mps_bits_seen.add(tuple(bits))
        assert mps_bits_seen == set(product((0, 1), repeat=N))
        audit_log.add(f"mps_exact_N{N}")

    audit_log.add("hypergraph_and_counterexamples")


# ---------------------------------------------------------------------------
# 6. Ising Trigonometric Bounds (incl. Sharp (2-sqrt(2))/16), 2-Copy T^2 & Haar-Choi
# ---------------------------------------------------------------------------
def ising_trig_eval(
    t: Fraction,
    c_psi: Fraction,
    s_psi: Fraction,
    odd_k: bool,
    seen_inputs: set[tuple[Fraction, Fraction, bool]],
    audit_log: set[str],
    tag: str,
) -> None:
    # Exact rational Weierstrass parameterization of 2*tau in (0, pi/4):
    # t = tan(tau) in (0, sqrt(2)-1) => s = sin(2tau) = 2t/(1+t^2), c = cos(2tau) = (1-t^2)/(1+t^2)
    assert Fraction(0) < t and t * t + 2 * t < 1  # t < sqrt(2) - 1 <=> (t+1)^2 < 2
    s = (2 * t) / (1 + t * t)
    c = (1 - t * t) / (1 + t * t)
    assert s * s + c * c == 1 and Fraction(0) < s < c

    # (c_psi, s_psi) on unit circle with 0 <= c_psi <= 1/sqrt(2) <= s_psi
    assert c_psi * c_psi + s_psi * s_psi == 1
    assert Fraction(0) <= c_psi and 2 * c_psi * c_psi <= 1 and 2 * s_psi * s_psi >= 1

    u = c if odd_k else s   # |sin(2J)|
    v = s if odd_k else c   # |cos(2J)|
    assert u * u + v * v == 1
    assert u + v == c + s and u * v == c * s
    assert (u > v) == odd_k
    p = (1 + c_psi * v) / 2
    assert 2 * p == 1 + c_psi * v
    assert Fraction(1, 2) <= p <= Fraction(1)
    rz = (s_psi * u) / (1 + c_psi * v)
    assert 2 * p * rz == s_psi * u

    # Upper bound |rz| <= sqrt(1 - s^2) = c (exact!)
    assert rz <= c and rz * rz <= 1 - s * s
    # Lower bound |rz| >= (sqrt(2) - 1)*s <=> (rz/s + 1)^2 >= 2
    assert (rz / s + 1) ** 2 >= 2

    # Sharp Lemma 9 bound: p * eta >= ((2 - sqrt(2)) / 16) * s^2:
    #   Case 1 (transverse axis dominates): p * eta >= p * rz^2 / 4.
    #     Check Q := 4 * p * rz^2 / s^2 >= 2 - sqrt(2) <=> (Q >= 2) or ((2 - Q)^2 <= 2).
    q_sharp = (4 * p * rz * rz) / (s * s)
    assert q_sharp * (s * s) == 4 * p * rz * rz
    assert (q_sharp >= 2) or ((2 - q_sharp) ** 2 <= 2)
    #   Case 2 (Z axis dominates): eta = (1 - |rz|)/2 >= (1 - c)/2 >= s^2/4 and p >= 1/2 => p*eta >= s^2/8 >= ((2-sqrt(2))/16)*s^2.
    assert 2 * (1 - c) >= s * s

    seen_inputs.add((t, c_psi, odd_k))
    audit_log.add(f"ising_trig:{tag}")


def certify_ising_and_gate_identities(audit_log: set[str]) -> None:
    # --- 6A. Ising trigonometric inequalities over 288 distinct rational Weierstrass points ---
    t_grid = [Fraction(k, 40) for k in range(1, 17)]   # 1/40 .. 16/40 = 0.4 < 0.4142
    q_grid = [Fraction(k, 20) for k in range(0, 9)]    # 0 .. 8/20 = 0.4 < 0.4142
    expected_ising: set[tuple[Fraction, Fraction, bool]] = set()
    seen_ising: set[tuple[Fraction, Fraction, bool]] = set()
    for it, t in enumerate(t_grid):
        for iq, q in enumerate(q_grid):
            c_psi = (2 * q) / (1 + q * q)
            s_psi = (1 - q * q) / (1 + q * q)
            for odd_k in (False, True):
                expected_ising.add((t, c_psi, odd_k))
                ising_trig_eval(t, c_psi, s_psi, odd_k, seen_ising, audit_log, f"{it}_{iq}_{int(odd_k)}")
    assert len(expected_ising) == 288
    assert seen_ising == expected_ising

    # Explicit non-symmetric parity anchor: t = 1/40 => s = 80/1601, c = 1599/1601
    t_chk = Fraction(1, 40)
    assert (2 * t_chk) / (1 + t_chk * t_chk) == Fraction(80, 1601)
    assert (1 - t_chk * t_chk) / (1 + t_chk * t_chk) == Fraction(1599, 1601)

    # Exact endpoint check (no division by s): J = pi/4, alpha = 0 => tau = 0, s = 0, c = 1, c_psi = 0, s_psi = 1, odd_k = True
    p_end = Fraction(1, 2) * (1 + 0 * 0)
    rz_end = Fraction(1 * 1, 1 + 0 * 0)
    eta_end = (1 - rz_end) / 2
    assert isinstance(p_end, Fraction) and isinstance(rz_end, Fraction) and isinstance(eta_end, Fraction)
    assert p_end == Fraction(1, 2) and rz_end == 1 and eta_end == 0 and p_end * eta_end == 0
    audit_log.add("ising_endpoint")

    # Verify sharp asymptotic ratios at alpha = pi/8 (a = 1/sqrt(2)), beta = 0, J = tau -> 0 in Q[sqrt(2)]:
    # Exact ratios:
    #   R_prod(tau) = (p * eta) / (((2 - sqrt(2)) / 16) * s^2) = 2 / (1 + c)
    #   R_eta(tau)  = eta / (((3 - 2*sqrt(2)) / 4) * s^2) = 2*(1 + a) / ((1 + c)*(1 + a*c))
    def q2_mul(x: tuple[Fraction, Fraction], y: tuple[Fraction, Fraction]) -> tuple[Fraction, Fraction]:
        return (x[0] * y[0] + 2 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])

    # Algebraic identity in Q[sqrt(2)]: (2 + sqrt(2))*(3 - 2*sqrt(2)) == 2 - sqrt(2)
    assert q2_mul((Fraction(2), Fraction(1)), (Fraction(3), Fraction(-2))) == (Fraction(2), Fraction(-1))
    sharp_c_prod = (Fraction(2, 16), Fraction(-1, 16))      # (2 - sqrt(2))/16
    sharp_c_eta = (Fraction(3, 4), Fraction(-2, 4))         # (3 - 2*sqrt(2))/4
    sharp_t_expected = {Fraction(1, 10), Fraction(1, 100), Fraction(1, 1000)}
    sharp_t_seen: set[Fraction] = set()
    for t_s in (Fraction(1, 10), Fraction(1, 100), Fraction(1, 1000)):
        s_s = (2 * t_s) / (1 + t_s * t_s)
        c_s = (1 - t_s * t_s) / (1 + t_s * t_s)
        assert s_s * s_s + c_s * c_s == 1 and Fraction(0) < c_s < 1
        # Exact: (1 - a) = (2 - sqrt(2))/2, so p_eta = ((2 - sqrt(2))/8)*(1 - c) = ((2 - sqrt(2))/16)*s^2*(2/(1 + c))
        p_eta_q2 = q2_mul((Fraction(1) - c_s, Fraction(0)), (Fraction(1, 4), Fraction(-1, 8)))
        ratio1 = Fraction(2) / (1 + c_s)
        assert ratio1 * (1 + c_s) == 2
        assert p_eta_q2 == q2_mul((ratio1 * s_s * s_s, Fraction(0)), sharp_c_prod)
        assert Fraction(1) < ratio1 < 1 + 2 * t_s * t_s
        # Exact identity for R_eta(tau) = 2*(1 + a) / ((1 + c)*(1 + a*c)):
        # 2*(1 + a)*((3 - 2*sqrt(2))/4)*s^2 == (1 + c)*(1 - c)*((1 - a)/2)
        lhs_r2 = q2_mul(q2_mul((Fraction(2), Fraction(1)), sharp_c_eta), (s_s * s_s, Fraction(0)))
        rhs_r2 = q2_mul((1 + c_s, Fraction(0)), q2_mul((Fraction(1) - c_s, Fraction(0)), (Fraction(1, 2), Fraction(-1, 4))))
        assert lhs_r2 == rhs_r2
        assert Fraction(1) - c_s < 2 * t_s * t_s
        sharp_t_seen.add(t_s)
    assert sharp_t_seen == sharp_t_expected
    audit_log.add("ising_sharp_ratios")

    # --- 6B. Exact 2-copy |T>^2 rank-2 stabilizer decomposition in Q[zeta_8] ---
    # 2 |T>^2 = (|00> + i|11>) + zeta_8 (|01> + |10>)
    zeta8 = Cyc.zeta_pow(4, 1)
    i8 = Cyc.zeta_pow(4, 2)
    one8 = Cyc.scalar(4, 1)
    minus1_8 = Cyc.scalar(4, -1)
    z8 = Cyc.zero(4)
    # Lock zeta8 independently as the positive primitive 8th root (zeta8^2 == i8, coordinate (0,1,0,0))
    assert zeta8.c == (Fraction(0), Fraction(1), Fraction(0), Fraction(0))
    assert zeta8 * zeta8 == i8 and i8 * i8 == minus1_8
    t_single = (one8, zeta8)
    t_raw_sq = tuple(t_single[a] * t_single[b] for a in (0, 1) for b in (0, 1))
    assert t_raw_sq == (one8, zeta8, zeta8, i8)
    s_term1 = (one8, z8, z8, i8)                      # |00> + i|11>
    s_term2 = (z8, zeta8, zeta8, z8)                  # zeta_8 * (|01> + |10>)
    assert tuple(a + b for a, b in zip(s_term1, s_term2)) == t_raw_sq

    # Independently verify s_term1 is stabilized by (+Z_0 Z_1, +X_0 Y_1) and s_term2 by (-Z_0 Z_1, +X_0 X_1)
    def apply_zz(v: tuple[Cyc, ...]) -> tuple[Cyc, ...]:
        return (v[0], -v[1], -v[2], v[3])

    def apply_xx(v: tuple[Cyc, ...]) -> tuple[Cyc, ...]:
        return (v[3], v[2], v[1], v[0])

    def apply_xy(v: tuple[Cyc, ...]) -> tuple[Cyc, ...]:
        # X_0 Y_1: |00>->i|11>, |01>->-i|10>, |10>->i|01>, |11>->-i|00>
        return (-i8 * v[3], i8 * v[2], -i8 * v[1], i8 * v[0])

    assert apply_zz(s_term1) == s_term1 and apply_xy(s_term1) == s_term1
    assert apply_zz(s_term2) == tuple(minus1_8 * x for x in s_term2) and apply_xx(s_term2) == s_term2
    audit_log.add("two_t_exact_rank")

    # --- 6C. Exact Haar 2-Design Choi Identity E[X f] = (1 + d F_e)/(d + 1) ---
    expected_fe_golden = {2: Fraction(7, 20), 3: Fraction(5, 72), 4: Fraction(3, 56)}
    for d in (2, 3, 4):
        W = [[Cyc.zero(2) for _ in range(d)] for _ in range(d)]
        for r in range(d):
            W[(r + 1) % d][r] = Cyc.zeta_pow(2, r)
        w_pairs_seen: set[tuple[int, int]] = set()
        for r in range(d):
            for c_idx in range(d):
                acc = Cyc.zero(2)
                for k in range(d):
                    acc = acc + W[k][r].conj() * W[k][c_idx]
                assert acc == (Cyc.scalar(2, 1) if r == c_idx else Cyc.zero(2))
                w_pairs_seen.add((r, c_idx))
        assert w_pairs_seen == {(r, c) for r in range(d) for c in range(d)}

        A_list = []
        a_entries_seen: set[tuple[int, int, int]] = set()
        for idx_k in (0, 1):
            A = [[Cyc.zero(2) for _ in range(d)] for _ in range(d)]
            for r in range(d):
                for c_idx in range(d):
                    re_v = Fraction((r + 2 * c_idx + idx_k) % 3 - 1, 4 * d)
                    im_v = Fraction((2 * r - c_idx + 1 + idx_k) % 3 - 1, 4 * d)
                    A[r][c_idx] = Cyc(2, (re_v, im_v))
                    a_entries_seen.add((idx_k, r, c_idx))
            A_list.append(A)
        assert len(A_list) == 2 and A_list[0] != A_list[1]
        assert a_entries_seen == {(idx_k, r, c) for idx_k in (0, 1) for r in range(d) for c in range(d)}

        lhs_sum = Cyc.zero(2)
        tr_M = Fraction(0)
        fe_num = Fraction(0)
        kraus_ids_seen: set[int] = set()
        for idx_k, A in enumerate(A_list):
            kraus_ids_seen.add(idx_k)
            B = [[Cyc.zero(2) for _ in range(d)] for _ in range(d)]
            for r in range(d):
                for c_idx in range(d):
                    acc = Cyc.zero(2)
                    for k in range(d):
                        acc = acc + W[k][r].conj() * A[k][c_idx]
                    B[r][c_idx] = acc
            term_I = Cyc.zero(2)
            term_SWAP = Cyc.zero(2)
            for a in range(d):
                for c_idx in range(d):
                    term_I = term_I + B[a][a] * B[c_idx][c_idx].conj()
                    term_SWAP = term_SWAP + B[a][c_idx] * B[a][c_idx].conj()
            lhs_sum = lhs_sum + term_I + term_SWAP
            # Compute Tr(W^dag A) directly from raw W and A (independent of B!)
            tr_wdag_a = Cyc.zero(2)
            for r in range(d):
                for c_idx in range(d):
                    tr_wdag_a = tr_wdag_a + W[r][c_idx].conj() * A[r][c_idx]
                    tr_M += (A[r][c_idx] * A[r][c_idx].conj()).real_scalar()
            fe_num += (tr_wdag_a * tr_wdag_a.conj()).real_scalar()

        assert kraus_ids_seen == {0, 1}
        p_bar = tr_M / d
        assert p_bar > 0
        E_Xf = lhs_sum.real_scalar() / (d * (d + 1) * p_bar)
        F_e = fe_num / (d * d * p_bar)
        assert F_e == expected_fe_golden[d]
        rhs = (1 + d * F_e) / (d + 1)
        assert E_Xf == rhs
        audit_log.add(f"haar_choi_d{d}")

    # --- 6D. Exact marginal density integral E[(u - Y)_+] = u - 1 + (1 - u/d)^d <= u^2 / 2 ---
    # Directly integrate polynomial g_d(y) = ((d-1)/d)*(1 - y/d)^(d-2) term-by-term to confirm closed form!
    expected_u_set = {Fraction(num, 10) for num in range(1, 11)}
    for d in (2, 3, 4, 5, 8, 16):
        # g_d(y) = sum_{k=0}^{d-2} c_k y^k, with c_k = ((d-1)/d) * C(d-2, k) * (-1/d)^k
        g_coeffs = [
            Fraction(d - 1, d) * comb(d - 2, k) * (Fraction(-1, d) ** k)
            for k in range(d - 1)
        ]
        # Verify density integrates to 1 over [0, d]:
        total_mass = sum(g_coeffs[k] * (Fraction(d) ** (k + 1)) / (k + 1) for k in range(d - 1))
        assert total_mass == 1
        u_seen: set[Fraction] = set()
        for num in range(1, 11):
            u = Fraction(num, 10)
            # Direct polynomial integral int_0^u (u - y) g_d(y) dy = sum_k c_k u^(k+2) / ((k+1)*(k+2))
            hinge_int = sum(
                g_coeffs[k] * (u ** (k + 2)) / ((k + 1) * (k + 2))
                for k in range(d - 1)
            )
            closed_val = u - 1 + ((1 - u / d) ** d)
            assert hinge_int == closed_val
            assert Fraction(0) <= closed_val <= (u * u) / 2
            # Direct CDF integral int_0^u g_d(y) dy = 1 - (1 - u/d)^(d-1) <= u
            cdf_int = sum(g_coeffs[k] * (u ** (k + 1)) / (k + 1) for k in range(d - 1))
            assert cdf_int == 1 - ((1 - u / d) ** (d - 1))
            assert cdf_int <= u
            u_seen.add(u)
        assert u_seen == expected_u_set
        audit_log.add(f"haar_hinge_d{d}")

    # --- 6E. Exact Nullity Product Fidelity Binomial Moment Identity ---
    binom_seen: set[tuple[int, Fraction]] = set()
    mu_vals = (Fraction(1, 3), Fraction(4, 5), Fraction(9, 10))
    for s in range(1, 11):
        for mu_r in mu_vals:
            lhs = sum(comb(s, h) * (mu_r ** h) for h in range(s + 1)) * Fraction(1, 2 ** s)
            rhs = ((1 + mu_r) / 2) ** s
            assert lhs == rhs
            binom_seen.add((s, mu_r))
    assert binom_seen == {(s, m) for s in range(1, 11) for m in mu_vals}
    audit_log.add("nullity_binomial_moments")

    # --- 6F. Theorem 5(3) Scaling Examples: 1/(2m^2) trivialization & 3/sqrt(m) separation ---
    # Example 1: V_m = exp(-i theta_m Z) with theta_m = 2*arctan(t_m), t_m = 1/(2m^2)
    #   cos(theta_m) = (4m^4 - 1)/(4m^4 + 1), sin(theta_m) = 4m^2/(4m^4 + 1),
    #   F_e(I, W_m) = |Tr(V_m)/2|^{2m} = cos^{2m}(theta_m) = (1 - sin^2(theta_m))^m > 1 - 1/m^3.
    for m_ex in (8, 32, 128):
        t_ex = Fraction(1, 2 * m_ex * m_ex)
        m4 = m_ex ** 4
        cos_th = Fraction(4 * m4 - 1, 4 * m4 + 1)
        sin_th = Fraction(4 * (m_ex ** 2), 4 * m4 + 1)
        assert cos_th == (1 - t_ex * t_ex) / (1 + t_ex * t_ex)
        assert sin_th == (2 * t_ex) / (1 + t_ex * t_ex)
        assert cos_th * cos_th + sin_th * sin_th == 1
        fe_id = cos_th ** (2 * m_ex)
        assert fe_id == (1 - sin_th * sin_th) ** m_ex
        assert Fraction(0) < fe_id < Fraction(1)
        assert fe_id > 1 - Fraction(1, m_ex ** 3)
        assert m_ex * sin_th * sin_th < Fraction(1, m_ex ** 3)
        audit_log.add(f"thm5_triv_m{m_ex}")

    # Example 2: theta_m = 3/sqrt(m) (F_0 = 1/2, F_e >= 1/16) via exact perfect-square upper bound:
    #   x = 6/sqrt(m), x^2 = 36/m <= 9/16 (for m >= 64).
    #   0 < cos(x) < 1 - x^2/2 + x^4/24 = (1 - x^2/4)^2 - x^4/48 < (1 - x^2/4)^2,
    #   so sqrt(cos(x)) < 1 - 9/m and q_m = (1 + sqrt(cos(x)))/2 < 1 - 9/(2m).
    for k_rt in (8, 16, 64):
        m_sq = k_rt * k_rt
        x_sq = Fraction(36, m_sq)
        assert Fraction(0) < x_sq <= Fraction(9, 16)
        mu_hi = 1 - x_sq / 2 + (x_sq * x_sq) / 24
        assert mu_hi == Fraction(1) - Fraction(18, m_sq) + Fraction(54, m_sq * m_sq)
        r_hi = 1 - x_sq / 4
        assert r_hi == Fraction(1) - Fraction(9, m_sq)
        assert Fraction(0) < r_hi < Fraction(1)
        assert r_hi * r_hi - mu_hi == (x_sq * x_sq) / 48 and r_hi * r_hi > mu_hi
        q_hi = (1 + r_hi) / 2
        assert 2 * q_hi == 1 + r_hi and q_hi == Fraction(1) - Fraction(9, 2 * m_sq)
        q_pow_hi = q_hi ** m_sq
        assert (1 << m_sq) * q_pow_hi == (1 + r_hi) ** m_sq
        assert Fraction(0) < q_pow_hi < Fraction(1, 16)
        chord_coeff_lo = (Fraction(1, 16) - q_pow_hi) / (1 - q_pow_hi)
        assert 16 * ((1 - q_pow_hi) * chord_coeff_lo + q_pow_hi) == 1
        assert 10000 * chord_coeff_lo > 519
        audit_log.add(f"thm5_sep_m{m_sq}")

    # Uniform all-(m >= 64) certificate: (1 - 9/(2m))^m < e^{-9/2} < 1 / sum_{j=0}^{16} (9/2)^j / j!
    exp_9_2_lo = Fraction(0)
    fact_j = 1
    for j in range(17):
        if j > 0:
            fact_j *= j
        exp_9_2_lo += (Fraction(9, 2) ** j) / fact_j
    # Independent reverse Horner evaluation of sum_{j=0}^{16} (9/2)^j / j! + exact rational golden lock
    exp_9_2_horner = Fraction(1)
    for j_rev in range(16, 0, -1):
        exp_9_2_horner = Fraction(1) + exp_9_2_horner * Fraction(9, 2 * j_rev)
    assert exp_9_2_lo == exp_9_2_horner
    assert exp_9_2_lo == Fraction(15392252916078331, 170993385472000)
    q_lim_hi = Fraction(1) / exp_9_2_lo
    assert isinstance(q_lim_hi, Fraction) and q_lim_hi * exp_9_2_lo == 1
    assert Fraction(0) < q_lim_hi < Fraction(1, 16)
    assert 9481 * q_lim_hi < 106
    chord_all_m_lo = (Fraction(1, 16) - q_lim_hi) / (1 - q_lim_hi)
    assert isinstance(chord_all_m_lo, Fraction)
    assert 16 * ((1 - q_lim_hi) * chord_all_m_lo + q_lim_hi) == 1
    assert 10000 * chord_all_m_lo > 519
    audit_log.add("thm5_sep_all_m")

    audit_log.add("ising_and_gate_identities")


# ---------------------------------------------------------------------------
# 7. Exact Proposition 1 (X/Z-Only Single-Qubit Local Magic Extraction)
# ---------------------------------------------------------------------------
def single_qubit_bloch(a: Cyc, b: Cyc) -> tuple[Fraction, Fraction, Fraction]:
    na = (a * a.conj()).real_scalar()
    nb = (b * b.conj()).real_scalar()
    n2 = na + nb
    assert n2 > 0
    cross = a.conj() * b
    rx = (2 * cross.c[0]) / n2
    ry = (2 * cross.c[1]) / n2
    rz = (na - nb) / n2
    assert rx * rx + ry * ry + rz * rz == 1
    return rx, ry, rz


def single_qubit_max_bloch_sq(a: Cyc, b: Cyc) -> Fraction:
    rx, ry, rz = single_qubit_bloch(a, b)
    return max(rx * rx, ry * ry, rz * rz)


def certify_xz_local_extraction(audit_log: set[str]) -> None:
    one = Cyc.scalar(2, 1)
    minus1 = Cyc.scalar(2, -1)
    i4 = Cyc.zeta_pow(2, 1)
    z4 = Cyc.zero(2)
    assert i4.c == (Fraction(0), Fraction(1))

    # 1) Pure-Y-phase entangled 2-qubit state: |psi> = (3|00> + 4i|01> + 4i|10> + 3|11>) / (5*sqrt(2))
    #    Project qubit 0 directly onto <0| from the 4-component 2-qubit state vector!
    psi_ymag = (
        Cyc.scalar(2, 3),
        Cyc(2, (Fraction(0), Fraction(4))),
        Cyc(2, (Fraction(0), Fraction(4))),
        Cyc.scalar(2, 3),
    )
    assert tuple(a.c for a in psi_ymag) == (
        (Fraction(3), Fraction(0)),
        (Fraction(0), Fraction(4)),
        (Fraction(0), Fraction(4)),
        (Fraction(3), Fraction(0)),
    )
    assert sum((a * a.conj()).real_scalar() for a in psi_ymag) == 50
    ymag_proj0 = (psi_ymag[0], psi_ymag[1])  # (<0| x I)|psi_ymag>
    assert single_qubit_bloch(ymag_proj0[0], ymag_proj0[1]) == (
        Fraction(0),
        Fraction(24, 25),
        Fraction(-7, 25),
    )
    m2_ymag = single_qubit_max_bloch_sq(ymag_proj0[0], ymag_proj0[1])
    assert m2_ymag == Fraction(576, 625) and m2_ymag < 1
    audit_log.add("xz_proj_ymag")

    # 2) CS|++> = (|00> + |01> + |10> + i|11>) / 2
    #    Project qubit 0 directly onto <+| = (<0| + <1|)/sqrt(2) from the 4-component state vector!
    psi_cs = (one, one, one, i4)
    assert tuple(a.c for a in psi_cs) == (
        (Fraction(1), Fraction(0)),
        (Fraction(1), Fraction(0)),
        (Fraction(1), Fraction(0)),
        (Fraction(0), Fraction(1)),
    )
    assert sum((a * a.conj()).real_scalar() for a in psi_cs) == 4
    cs_proj_plus = (psi_cs[0] + psi_cs[2], psi_cs[1] + psi_cs[3])  # proportional to (<+| x I)|psi_cs>
    assert cs_proj_plus == (Cyc.scalar(2, 2), one + i4)
    assert single_qubit_bloch(cs_proj_plus[0], cs_proj_plus[1]) == (
        Fraction(2, 3),
        Fraction(2, 3),
        Fraction(1, 3),
    )
    m2_cs = single_qubit_max_bloch_sq(cs_proj_plus[0], cs_proj_plus[1])
    assert m2_cs == Fraction(4, 9) and m2_cs < 1
    audit_log.add("xz_proj_cs")

    # 3) CCZ|+++> = (sum (-1)^(x0 x1 x2) |x0 x1 x2>) / (2*sqrt(2))
    #    Lock all 8 input coordinates explicitly, then contract directly against <++| x I.
    psi_ccz = tuple(
        minus1 if (x0 and x1 and x2) else one
        for x0 in (0, 1)
        for x1 in (0, 1)
        for x2 in (0, 1)
    )
    assert len(psi_ccz) == 8 and tuple(a.c for a in psi_ccz) == (
        (Fraction(1), Fraction(0)),
        (Fraction(1), Fraction(0)),
        (Fraction(1), Fraction(0)),
        (Fraction(1), Fraction(0)),
        (Fraction(1), Fraction(0)),
        (Fraction(1), Fraction(0)),
        (Fraction(1), Fraction(0)),
        (Fraction(-1), Fraction(0)),
    )
    assert sum((a * a.conj()).real_scalar() for a in psi_ccz) == 8
    amp0 = z4
    amp1 = z4
    ccz_bits_seen: set[tuple[int, int]] = set()
    for x0 in (0, 1):
        for x1 in (0, 1):
            ccz_bits_seen.add((x0, x1))
            idx0 = (x0 << 2) | (x1 << 1)
            idx1 = idx0 | 1
            prev0, prev1 = amp0, amp1
            amp0 = amp0 + psi_ccz[idx0]
            amp1 = amp1 + psi_ccz[idx1]
            assert amp0.c == (prev0 + psi_ccz[idx0]).c
            assert amp1.c == (prev1 + psi_ccz[idx1]).c
    assert ccz_bits_seen == {(0, 0), (0, 1), (1, 0), (1, 1)}
    assert amp0 == Cyc.scalar(2, 4) and amp1 == Cyc.scalar(2, 2)
    assert ((amp0 * amp0.conj()).real_scalar() + (amp1 * amp1.conj()).real_scalar()) == 20
    assert single_qubit_bloch(amp0, amp1) == (Fraction(4, 5), Fraction(0), Fraction(3, 5))
    m2_ccz = single_qubit_max_bloch_sq(amp0, amp1)
    assert m2_ccz == Fraction(16, 25) and m2_ccz < 1
    audit_log.add("xz_proj_ccz")

    # 4) Stabilizer GHZ_3 = (|000> + |111>)/sqrt(2): 16 distinct ordered real {Z+, Z-, X+, X-} pairs
    #    yield 14 nonzero stabilizer outputs (max^2 == 1) and 2 vanishing outcomes.
    expected_xz_bras = {(one, z4), (z4, one), (one, one), (one, minus1)}
    xz_bras = ((one, z4), (z4, one), (one, one), (one, minus1))
    assert len(xz_bras) == 4 and set(xz_bras) == expected_xz_bras
    assert all(b[0].c[1] == 0 and b[1].c[1] == 0 for b in xz_bras)
    ghz_pairs_seen: set[tuple[tuple[Cyc, Cyc], tuple[Cyc, Cyc]]] = set()
    ghz_nonzero = 0
    ghz_zero = 0
    for b0 in xz_bras:
        for b1 in xz_bras:
            ghz_pairs_seen.add((b0, b1))
            c0 = b0[0] * b1[0]
            c1 = b0[1] * b1[1]
            if c0.is_zero() and c1.is_zero():
                ghz_zero += 1
            else:
                assert single_qubit_max_bloch_sq(c0, c1) == 1
                ghz_nonzero += 1
    assert len(ghz_pairs_seen) == 16
    assert ghz_nonzero == 14 and ghz_zero == 2 and ghz_nonzero + ghz_zero == 16
    audit_log.add("xz_proj_ghz3")
    audit_log.add("xz_local_extraction")


# ---------------------------------------------------------------------------
# Main Runner & Exact Coverage Lock
# ---------------------------------------------------------------------------
def main() -> None:
    audit_log: set[str] = set()

    audit_ast_purity(audit_log)
    certify_octahedral_and_concavity(audit_log)
    certify_bk15_and_steane(audit_log)
    certify_weak_magic_xx(audit_log)
    certify_hypergraph_and_counterexamples(audit_log)
    certify_ising_and_gate_identities(audit_log)
    certify_xz_local_extraction(audit_log)

    required_keys = {
        "ast_purity",
        "octahedral_and_concavity",
        "bk15_d0_bound",
        "code5_checkpoints",
        "steane_713",
        "bk15_and_steane",
        "bk15_eval:round1",
        "bk15_eval:round2",
        "bk15_eval:round3",
        "weak_magic_xx",
        "stab_rays_512",
        "nonstab_neg_control",
        "hypergraph_and_counterexamples",
        "walsh_r3",
        "walsh_r4",
        "walsh_r5",
        "hyp_lattice_r3",
        "hyp_lattice_r4",
        "hyp_lattice_r5",
        "hyp_lattice_r6",
        "K_4_rank4",
        "K_6_rank4",
        "K_8_rank4",
        "mps_exact_N4",
        "mps_exact_N6",
        "ising_endpoint",
        "ising_sharp_ratios",
        "two_t_exact_rank",
        "nullity_binomial_moments",
        "thm5_triv_m8",
        "thm5_triv_m32",
        "thm5_triv_m128",
        "thm5_sep_m64",
        "thm5_sep_m256",
        "thm5_sep_m4096",
        "thm5_sep_all_m",
        "ising_and_gate_identities",
        "xz_proj_ymag",
        "xz_proj_cs",
        "xz_proj_ccz",
        "xz_proj_ghz3",
        "xz_local_extraction",
    }
    required_keys |= {f"bk15_eval:interp_{n}" for n in range(16)}
    required_keys |= {f"alt_cut_N{2 * l_half}" for l_half in range(2, 9)}
    required_keys |= {f"haar_choi_d{d}" for d in (2, 3, 4)}
    required_keys |= {f"haar_hinge_d{d}" for d in (2, 3, 4, 5, 8, 16)}
    required_keys |= {
        f"ising_trig:{it}_{iq}_{ok}"
        for it in range(16)
        for iq in range(9)
        for ok in (0, 1)
    }
    required_keys |= {
        f"xx_bell:{u.numerator}/{u.denominator},{v.numerator}/{v.denominator}"
        for u, v in build_weak_magic_grid()
    }

    assert len(required_keys) == 550, f"Unexpected required_keys count: {len(required_keys)}"
    assert audit_log == required_keys, (
        f"Exact coverage lock failed! missing={sorted(required_keys - audit_log)}, "
        f"extra={sorted(audit_log - required_keys)}"
    )
    assert len(audit_log) == len(required_keys)

    print("PASS: verify_paper5_approximate_rank.py — ALL LISTED EXACT CERTIFICATES VERIFIED!")
    print(f"  - AST syntax/import guardrail clean (stdlib only, exact coverage lock: {len(audit_log)} keys)")
    print("  - O_24 transitivity (24/24) + concavity endpoint (4107 > 4096) + u_0 = 92/1000 certified")
    print("  - BK-15 32,768-vector MacWilliams + 8-case teleportation + perfect-square monotonicity + 3*d_* > 2^-23 = d_0 certified")
    print("  - Steane [[7,1,3]] 64-pair exact moments + 5-qubit code rational checkpoints (2/5 expands, 9/25 contracts) certified")
    print("  - Weak-magic 2-copy XxX Bell amplification & h(u)=u(1+u) on 188 distinct rational points certified")
    print("  - r=3 512/512 distinct full-support stab Phi=1 + 3-qubit non-stab Phi=-1 neg control, Walsh r=3..5, r=3..6 lattice counterexamples, K_{4,6,8} rank<=4, N=4,6 MPS certified")
    print("  - Ising sharp (2-sqrt(2))/16 bounds (288 points + endpoint + Q[sqrt(2)] sharp ratios), 2|T>^2, Haar-Choi, hinge & Thm 5(3) scaling certified")


if __name__ == "__main__":
    main()
