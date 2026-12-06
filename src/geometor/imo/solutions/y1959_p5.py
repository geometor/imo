"""IMO 1959/5 — Twin Squares on a Segment, Concurrency, Fixed Point & Midpoint Locus.

Problem statement:
    An arbitrary point M is selected in the interior of the segment AB. The squares
    AMCD and MBEF are constructed on the same side of AB, with the segments AM and
    MB as their respective bases. The circles circumscribed about these squares, with
    centers P and Q, intersect at M and also at another point N. Let N' denote the
    point of intersection of the straight lines AF and BC.
    (a) Prove that the points N and N' coincide.
    (b) Prove that the straight lines MN pass through a fixed point S independent of M.
    (c) Find the locus of the midpoints of the segments PQ as M varies between A and B.
"""

from __future__ import annotations

import sympy as sp
from geometor.imo.workbench import CheckResult, VerificationReport, imo_solution
from geometor.model import Model
from geometor.model.invariants import line_spread, quadrance

__all__ = [
    "build_model",
    "verify",
]


def build_model() -> Model:
    """Construct the exact rational geometric model for IMO 1959/5.

    Uses asymmetric rational seed ``A = (0, 0)``, ``B = (10, 0)``, ``M = (4, 0)``
    (zero accidental symmetry, 100% exact over ``Q``!):

    - Square ``AMCD``: ``A(0,0), M(4,0), C(4,4), D(0,4)`` with center ``P(2,2)``.
    - Square ``MBEF``: ``M(4,0), B(10,0), E(10,6), F(4,6)`` with center ``Q(7,3)``.
    - Circumcircles ``omega1 = (P, M)`` and ``omega2 = (Q, M)`` meet again at
      exact rational point ``N = (40/13, 60/13) = AF ∩ BC``.
    - Line ``MN`` passes through fixed point ``S = (5, -5)`` (midpoint of lower
      semicircle on ``AB``).
    - Midpoint ``K = (9/2, 5/2)`` of ``PQ`` lies on the open locus segment ``K1 K2``
      from ``(5/2, 5/2)`` to ``(15/2, 5/2)`` parallel to ``AB`` at height ``AB / 4``.

    Returns:
        Exact float-free ``geometor.model.Model`` construction.
    """
    model = Model(name="imo_1959_p5", auto_intersect=False, enable_logging=False)

    # Given segment AB and interior point M (asymmetric rational ratio 4:6)
    pt_a = model.set_point(sp.Integer(0), sp.Integer(0), ID="A", classes=["given"])
    pt_b = model.set_point(sp.Integer(10), sp.Integer(0), ID="B", classes=["given"])
    pt_m = model.set_point(sp.Integer(4), sp.Integer(0), ID="M", classes=["given"])
    _ = model.construct_segment(pt_a, pt_b, classes=["given"])

    # Square AMCD on base AM
    pt_c = model.set_point(sp.Integer(4), sp.Integer(4), ID="C")
    pt_d = model.set_point(sp.Integer(0), sp.Integer(4), ID="D")
    _ = model.construct_polygon([pt_a, pt_m, pt_c, pt_d])

    # Square MBEF on base MB
    pt_e = model.set_point(sp.Integer(10), sp.Integer(6), ID="E")
    pt_f = model.set_point(sp.Integer(4), sp.Integer(6), ID="F")
    _ = model.construct_polygon([pt_m, pt_b, pt_e, pt_f])

    # Centers P and Q and circumcircles of both squares
    pt_p = model.set_point(sp.Integer(2), sp.Integer(2), ID="P", classes=["center"])
    pt_q = model.set_point(sp.Integer(7), sp.Integer(3), ID="Q", classes=["center"])
    circ_p = model.construct_circle(pt_p, pt_m, classes=["circumcircle"])
    circ_q = model.construct_circle(pt_q, pt_m, classes=["circumcircle"])

    # Second intersection N of the two circumcircles (excluding M)
    pt_n = model.intersect(circ_p, circ_q, other_than=pt_m, ID="N", classes=["result"])

    # Part (a): Lines AF and BC meet at N' = N
    line_af = model.construct_line(pt_a, pt_f, classes=["bisector"])
    line_bc = model.construct_line(pt_b, pt_c, classes=["bisector"])

    # Part (b): Fixed point S = (5, -5) (midpoint of lower semicircle on AB) on line MN
    pt_o = model.set_point(sp.Integer(5), sp.Integer(0), ID="O", classes=["midpoint"])
    _ = model.construct_circle(pt_o, pt_a, guide=True)
    pt_s = model.set_point(sp.Integer(5), sp.Integer(-5), ID="S", classes=["golden"])
    line_mn = model.construct_line(pt_m, pt_n, classes=["axis"])

    # Part (c): Segment PQ, its midpoint K, and locus endpoints K1..K2 at height AB/4
    _ = model.construct_segment(pt_p, pt_q, classes=["median"])
    pt_k = model.set_point(sp.Rational(9, 2), sp.Rational(5, 2), ID="K", classes=["golden"])
    pt_k1 = model.set_point(sp.Rational(5, 2), sp.Rational(5, 2), ID="K1", classes=["midpoint"])
    pt_k2 = model.set_point(sp.Rational(15, 2), sp.Rational(5, 2), ID="K2", classes=["midpoint"])
    locus_seg = model.construct_segment(pt_k1, pt_k2, classes=["golden"])

    # Symbolic assertions on the exact Model
    model.assert_incident(pt_n, line_af, label="N_on_AF")
    model.assert_incident(pt_n, line_bc, label="N_on_BC")
    model.assert_perpendicular(line_af, line_bc, label="AF_perp_BC")
    model.assert_incident(pt_s, line_mn, label="S_on_MN")
    model.assert_collinear(pt_k1, pt_k, pt_k2, label="K_on_locus_segment")
    model.conclude(
        pt_n,
        pt_s,
        locus_seg,
        label="Verified (a) N = AF ∩ BC, (b) S on MN, (c) midpoint locus K1K2.",
    )
    return model


@imo_solution(
    "1959/5",
    title="Twin Squares: Concurrency, Fixed Point & Locus",
    method="Exact rational geometor.model + L2 parametric SymPy proof over Q(L, t)",
    field="Q(L, t)",
    toolsets=("geometor.model", "geometor.explorer", "geometor.wildberger", "sympy"),
    build_model_fn=build_model,
    summary=(
        "Placing A=(0,0), B=(L,0), M=(t,0) for arbitrary 0 < t < L proves all three "
        "parts identically as rational polynomial identities: (a) AF ⊥ BC meets at N, "
        "which lies on both circumcircles (diameters AC and BF); (b) MN always passes "
        "through the lower Thales semicircle midpoint S = (L/2, -L/2); (c) the midpoint "
        "K of PQ equals ((L + 2t)/4, L/4), tracing the open horizontal segment from "
        "(L/4, L/4) to (3L/4, L/4)."
    ),
    notes=(
        "(a) Direction vectors AF = (t, L-t) and BC = (t-L, t) have dot product 0, so "
        "AF ⊥ BC. Since M, C, F are collinear on x = t, ∠ANC = 90° and ∠BNF = 90°, "
        "putting N' = AF ∩ BC on both square circumcircles -> N' = N.",
        "(b) Since N lies on the upper Thales semicircle of AB and ∠ANM = ∠BNM = 45°, "
        "line MN bisects ∠ANB and passes through fixed lower-arc midpoint S = (L/2, -L/2).",
        "(c) P = (t/2, t/2) and Q = ((L+t)/2, (L-t)/2) give K = ((L+2t)/4, L/4), an open "
        "segment of length L/2 parallel to AB at distance L/4.",
    ),
)
def verify() -> VerificationReport:
    """Verify instantiated ``Model`` and full L2 generic proof over ``Q(L, t)`` for IMO 1959/5.

    Returns:
        :class:`VerificationReport` covering parts (a), (b), and (c) symbolically.
    """
    # 1. Generic L2 symbolic proof over arbitrary L > 0 and 0 < t < L
    length, t = sp.symbols("L t", positive=True)
    ax, ay = sp.Integer(0), sp.Integer(0)
    bx, by = length, sp.Integer(0)
    mx, my = t, sp.Integer(0)
    cx, cy = t, t
    fx, fy = t, length - t
    px, py = t / 2, t / 2
    qx, qy = (length + t) / 2, (length - t) / 2

    # Intersection N' = AF ∩ BC
    denom = t**2 + (length - t) ** 2
    nx = t**2 * length / denom
    ny = t * (length - t) * length / denom

    # (a) N' lies on AF, BC, omega_1 (center P, r^2 = t^2/2), omega_2 (center Q, r^2 = (L-t)^2/2)
    on_af = sp.simplify((fy - ay) * (nx - ax) - (fx - ax) * (ny - ay))
    on_bc = sp.simplify((cy - by) * (nx - bx) - (cx - bx) * (ny - by))
    on_w1 = sp.simplify((nx - px) ** 2 + (ny - py) ** 2 - t**2 / 2)
    on_w2 = sp.simplify((nx - qx) ** 2 + (ny - qy) ** 2 - (length - t) ** 2 / 2)
    af_perp_bc = sp.simplify((fx - ax) * (cx - bx) + (fy - ay) * (cy - by))

    # (b) Collinearity of M(t, 0), N(nx, ny), and fixed point S(L/2, -L/2)
    sx, sy = length / 2, -length / 2
    collinear_mns = sp.simplify((nx - mx) * (sy - my) - (ny - my) * (sx - mx))

    # (c) Midpoint K = (P + Q) / 2
    kx = sp.simplify((px + qx) / 2)
    ky = sp.simplify((py + qy) / 2)

    # 2. Instantiated Model checks
    model = build_model()
    pt_a = model.get_element_by_ID("A")
    pt_b = model.get_element_by_ID("B")
    pt_n = model.get_element_by_ID("N")
    pt_s = model.get_element_by_ID("S")
    pt_k = model.get_element_by_ID("K")
    line_an = model.construct_line(pt_a, pt_n, guide=True)
    line_bn = model.construct_line(pt_b, pt_n, guide=True)
    s_anb = sp.simplify(line_spread(line_an, line_bn))
    q_ms_check = sp.simplify(quadrance(pt_a, pt_s) - quadrance(pt_b, pt_s))

    checks = (
        CheckResult(
            name="part_a_N_equals_N_prime_generic",
            passed=bool(on_af == 0 and on_bc == 0 and on_w1 == 0 and on_w2 == 0),
            detail=(
                "For all L, t: N' = (t^2 L / (t^2+(L-t)^2), t(L-t)L / (t^2+(L-t)^2)) "
                "satisfies AF=0, BC=0, omega1=0, omega2=0"
            ),
        ),
        CheckResult(
            name="part_a_AF_perp_BC_and_spread",
            passed=bool(af_perp_bc == 0 and s_anb == 1),
            detail=f"Generic dot(AF, BC) = {af_perp_bc}; instantiated spread(AN, BN) = {s_anb}",
        ),
        CheckResult(
            name="part_b_fixed_point_S_collinear_generic",
            passed=bool(collinear_mns == 0 and q_ms_check == 0),
            detail="det(M, N, S) = 0 identically for S = (L/2, -L/2) independent of M",
        ),
        CheckResult(
            name="part_c_midpoint_locus_generic",
            passed=bool(
                sp.simplify(kx - (length + 2 * t) / 4) == 0
                and sp.simplify(ky - length / 4) == 0
                and sp.simplify(pt_k.y - sp.Rational(5, 2)) == 0
            ),
            detail=f"K(t) = ({kx}, {ky}): open segment (L/4, L/4)..(3L/4, L/4) parallel to AB",
        ),
    )
    return VerificationReport(
        problem_id="1959/5",
        title="Twin Squares: Concurrency, Fixed Point & Locus",
        passed=all(chk.passed for chk in checks),
        checks=checks,
    )
