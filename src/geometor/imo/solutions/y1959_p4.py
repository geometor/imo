"""IMO 1959/4 — Right Triangle with Geometric-Mean Median.

Problem statement:
    Construct a right triangle with given hypotenuse c such that the median
    drawn to the hypotenuse is the geometric mean of the two legs of the triangle.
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
    """Construct the exact straightedge-and-compass solution for IMO 1959/4.

    Uses hypotenuse ``AB`` of exact length ``c = 4`` over ``Q(sqrt(3))`` with
    zero floating-point coordinates:

    1. Given hypotenuse endpoints ``A = (-2, 0)``, ``B = (2, 0)`` and midpoint ``O = (0, 0)``.
    2. Thales circle ``Omega = (O, A)`` of radius ``c / 2 = 2``.
    3. Perpendicular to ``AB`` at ``O`` via equilateral poles ``U, V = (A, B) ∩ (B, A)``,
       meeting ``Omega`` at top pole ``T = (0, 2)``.
    4. Perpendicular bisector of ``OT`` via ``(O, T) ∩ (T, O)`` -> horizontal altitude line
       ``l`` at exact height ``h = c / 4 = 1`` through midpoint ``H = (0, 1)``.
    5. Intersections ``C = (sqrt(3), 1)`` and ``C1 = (-sqrt(3), 1)`` of ``l`` with ``Omega``
       yield the two symmetric solutions (15°–75°–90° right triangles).

    Returns:
        Exact float-free ``geometor.model.Model`` construction.
    """
    model = Model(name="imo_1959_p4", auto_intersect=False, enable_logging=False)

    # Given: hypotenuse AB of exact length c = 4, centered at origin O
    pt_a = model.set_point(sp.Integer(-2), sp.Integer(0), ID="A", classes=["given"])
    pt_b = model.set_point(sp.Integer(2), sp.Integer(0), ID="B", classes=["given"])
    pt_o = model.set_point(sp.Integer(0), sp.Integer(0), ID="O", classes=["midpoint"])

    line_ab = model.construct_line(pt_a, pt_b, classes=["guide"])
    _ = model.construct_segment(pt_a, pt_b, classes=["given"])

    # Step 1: Thales circle Omega with diameter AB (radius = c/2 = 2)
    thales = model.construct_circle(pt_o, pt_a, classes=["circumcircle"])

    # Step 2: Erect perpendicular at O via vesica (A, B) and (B, A)
    with model.subconstruction("perpendicular_at_O"):
        circ_ab = model.construct_circle(pt_a, pt_b, guide=True)
        circ_ba = model.construct_circle(pt_b, pt_a, guide=True)
        pt_u = model.intersect(circ_ab, circ_ba, side_of=(pt_a, pt_b, 1), ID="U", guide=True)
        pt_v = model.intersect(circ_ab, circ_ba, side_of=(pt_a, pt_b, -1), ID="V", guide=True)
        perp_o = model.construct_line(pt_v, pt_u, guide=True)

    # Top pole T = (0, 2) of Thales circle
    pt_t = model.intersect(perp_o, thales, side_of=(pt_a, pt_b, 1), ID="T", classes=["midpoint"])

    # Step 3: Bisect OT via (O, T) and (T, O); radical axis is exact altitude line y = c/4 = 1!
    with model.subconstruction("bisect_OT_for_h_equals_c_over_4"):
        circ_ot = model.construct_circle(pt_o, pt_t, guide=True)
        circ_to = model.construct_circle(pt_t, pt_o, guide=True)
        pt_p1 = model.intersect(circ_ot, circ_to, side_of=(pt_o, pt_t, 1), ID="P1", guide=True)
        pt_p2 = model.intersect(circ_ot, circ_to, side_of=(pt_o, pt_t, -1), ID="P2", guide=True)
        alt_line = model.construct_line(pt_p1, pt_p2, classes=["axis"])

    # Altitude foot H = (0, 1)
    _ = model.intersect(perp_o, alt_line, ID="H", classes=["midpoint"])

    # Step 4: Intersect altitude line y = c/4 with Thales circle Omega -> vertices C and C1
    pt_c = model.intersect(alt_line, thales, side_of=(pt_o, pt_t, -1), ID="C", classes=["result"])
    _ = model.intersect(alt_line, thales, side_of=(pt_o, pt_t, 1), ID="C1", classes=["result"])

    # Primary solution right triangle ABC and its median OC
    tri = model.construct_polygon([pt_a, pt_b, pt_c], classes=["golden"])
    _ = model.construct_segment(pt_o, pt_c, classes=["median"])
    line_ac = model.construct_line(pt_a, pt_c, guide=True)
    line_bc = model.construct_line(pt_b, pt_c, guide=True)

    # Model-level symbolic assertions
    model.assert_perpendicular(line_ac, line_bc, label="angle_ACB_is_right")
    model.assert_parallel(alt_line, line_ab, label="altitude_locus_parallel_to_AB")
    model.conclude(tri, label="Right triangle ABC constructed with OC^2 = AC * BC over Q(sqrt(3)).")
    return model


@imo_solution(
    "1959/4",
    title="Right Triangle with Geometric-Mean Median",
    method="Compass-and-straightedge construction via Thales circle + h = c/4 (geometor.model)",
    field="Q(sqrt(3))",
    toolsets=("geometor.model", "geometor.explorer", "geometor.elements", "sympy"),
    build_model_fn=build_model,
    summary=(
        "In any right triangle with hypotenuse c, the median to the hypotenuse has length "
        "m = c/2. Requiring m^2 = ab gives ab = c^2/4, so the altitude to the hypotenuse "
        "is h = ab/c = c/4. Intersecting the Thales semicircle on AB with the parallel line "
        "at distance c/4 yields the exact 15°–75°–90° triangle over Q(sqrt(3))."
    ),
    notes=(
        "Given hypotenuse AB of length c with midpoint O, draw Thales circle Omega = (O, A).",
        "Erect the perpendicular at O to meet Omega at top pole T (OT = c/2).",
        "The perpendicular bisector of OT is the horizontal locus at height h = c/4.",
        "Its intersections C, C1 with Omega satisfy Q(A,C)*Q(B,C) = Q(O,C)^2 identically.",
        "Generic symbolic verification proves the identity for every positive hypotenuse c > 0.",
    ),
)
def verify() -> VerificationReport:
    """Verify both the instantiated ``Model`` and generic symbolic proof for IMO 1959/4.

    Returns:
        :class:`VerificationReport` with exact Rational Trigonometry & algebraic checks.
    """
    model = build_model()
    pt_a = model.get_element_by_ID("A")
    pt_b = model.get_element_by_ID("B")
    pt_c = model.get_element_by_ID("C")
    pt_o = model.get_element_by_ID("O")

    q_ab = sp.simplify(quadrance(pt_a, pt_b))
    q_ac = sp.simplify(quadrance(pt_a, pt_c))
    q_bc = sp.simplify(quadrance(pt_b, pt_c))
    q_oc = sp.simplify(quadrance(pt_o, pt_c))

    line_ac = model.construct_line(pt_a, pt_c, guide=True)
    line_bc = model.construct_line(pt_b, pt_c, guide=True)
    line_ab = model.construct_line(pt_a, pt_b, guide=True)

    s_right = sp.simplify(line_spread(line_ac, line_bc))
    s_a = sp.simplify(line_spread(line_ab, line_ac))
    s_b = sp.simplify(line_spread(line_ab, line_bc))

    # Generic L2 symbolic proof for arbitrary hypotenuse c > 0
    c = sp.Symbol("c", positive=True)
    x_c = sp.sqrt(3) * c / 4
    y_c = c / 4
    q_ac_gen = sp.simplify((x_c + c / 2) ** 2 + y_c**2)
    q_bc_gen = sp.simplify((x_c - c / 2) ** 2 + y_c**2)
    q_oc_gen = sp.simplify(x_c**2 + y_c**2)
    pyth_gen = sp.simplify(q_ac_gen + q_bc_gen - c**2)
    gmean_gen = sp.simplify(q_ac_gen * q_bc_gen - q_oc_gen**2)

    checks = (
        CheckResult(
            name="right_angle_spread",
            passed=bool(s_right == 1),
            detail=f"spread(AC, BC) = {s_right} (exact right angle)",
        ),
        CheckResult(
            name="pythagoras_quadrance",
            passed=bool(sp.simplify(q_ac + q_bc - q_ab) == 0),
            detail=f"Q(A,C) + Q(B,C) = ({q_ac}) + ({q_bc}) = {q_ab} = Q(A,B)",
        ),
        CheckResult(
            name="geometric_mean_instantiated",
            passed=bool(sp.simplify(q_ac * q_bc - q_oc**2) == 0),
            detail=(
                f"Q(A,C)*Q(B,C) = {sp.simplify(q_ac * q_bc)} = "
                f"Q(O,C)^2 = {sp.simplify(q_oc**2)}"
            ),
        ),
        CheckResult(
            name="generic_c_pythagoras_and_gmean",
            passed=bool(pyth_gen == 0 and gmean_gen == 0),
            detail=(
                f"For all c > 0: Q(AC)+Q(BC)-c^2 = {pyth_gen}, "
                f"Q(AC)*Q(BC)-Q(OC)^2 = {gmean_gen}"
            ),
        ),
        CheckResult(
            name="exact_15_75_spreads",
            passed=bool(
                sp.simplify(s_a - (2 - sp.sqrt(3)) / 4) == 0
                and sp.simplify(s_b - (2 + sp.sqrt(3)) / 4) == 0
            ),
            detail=f"s(A) = {s_a} = sin^2(15°), s(B) = {s_b} = sin^2(75°)",
        ),
    )
    return VerificationReport(
        problem_id="1959/4",
        title="Right Triangle with Geometric-Mean Median",
        passed=all(chk.passed for chk in checks),
        checks=checks,
    )
