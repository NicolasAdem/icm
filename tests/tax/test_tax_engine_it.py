"""
test_tax_engine_it.py
Unit tests for the Italian Tax Engine (2025).

Run with:
    python -m pytest icm/tests/tax/test_tax_engine_it.py -v

Coverage:
    TestEmployeeSalary       — private-sector employee at low/mid/high gross
    TestCivilServant         — public-sector employee at low/mid/high gross
    TestSelfEmployedIncome   — Gestione Separata at low/mid/high gross
    TestEdgeCases            — zero, negative, floor, monotone, net ≤ gross
    TestTypeGuard            — unsupported income types raise ValueError
    TestBreakdown            — breakdown() internal consistency
    TestIrpefBrackets        — _apply_irpef_brackets() at every boundary
    TestSocialContribCeilings — boundary tests at prima fascia and massimale
    TestEmployerRates        — get_employer_social_contribution_rate() return values
    TestGoldenValues         — deterministic golden values (regression anchors)
    TestRelativeOrdering     — cross-type plausibility (employee > civil servant
                                ≈ private employee > self-employed at same gross)

All test amounts assume fraction_of_time=1.0 unless noted.
Golden values are anchored to the 2025 implementation as documented in the
engine module docstring; they are NOT taken from a third-party calculator
(Italian payroll calculators typically use 13 mensilità, which this engine
deliberately does not).
"""

import pytest
from icm.backend.engines.tax.tax_engine_it import (
    compute_net_monthly,
    breakdown,
    get_employer_social_contribution_rate,
    _apply_irpef_brackets,
)


# ─────────────────────────────────────────────────────────────────────────────
# 1. EmployeeSalary — low, mid, high gross
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployeeSalary:
    """
    Private-sector employees pay 9.19% INPS (FPLD), benefit from the Art. 13
    c. 1 detrazione (raised to 1,955 EUR in 2025), the bonus cuneo fiscale
    (RC ≤ 20,000 EUR), and the ulteriore detrazione (RC 20,000 – 40,000 EUR).
    """

    def test_low_gross_1500(self):
        """EUR 1,500/month — RC ≈ 16,355; bonus cuneo at 5.3% rate applies."""
        net = compute_net_monthly(1500.0, "EmployeeSalary", 1.0)
        assert 1100.0 <= net <= 1450.0, (
            f"EmployeeSalary EUR 1,500 — net {net} outside plausible range"
        )

    def test_mid_gross_2500(self):
        """EUR 2,500/month — RC ≈ 27,243; in 23% IRPEF bracket, ulteriore det €1,000."""
        net = compute_net_monthly(2500.0, "EmployeeSalary", 1.0)
        assert 1700.0 <= net <= 2100.0, (
            f"EmployeeSalary EUR 2,500 — net {net} outside plausible range"
        )

    def test_high_gross_6000(self):
        """EUR 6,000/month — RC crosses into 35% IRPEF bracket; no bonus or ulteriore."""
        net = compute_net_monthly(6000.0, "EmployeeSalary", 1.0)
        assert 3200.0 <= net <= 3900.0, (
            f"EmployeeSalary EUR 6,000 — net {net} outside plausible range"
        )


# ─────────────────────────────────────────────────────────────────────────────
# 2. CivilServant — low, mid, high gross
# ─────────────────────────────────────────────────────────────────────────────

class TestCivilServant:
    """
    Italian civil servants (dipendenti pubblici / statali) pay 8.80% INPS to
    the CTPS (Gestione Pubblica, ex INPDAP) — slightly lower than the 9.19%
    of private-sector employees. They benefit from the same Art. 13 c. 1
    detrazione, bonus cuneo, and ulteriore detrazione as private employees;
    NoiPA applies these automatically.
    """

    def test_low_gross_1500(self):
        net = compute_net_monthly(1500.0, "CivilServant", 1.0)
        assert 1100.0 <= net <= 1450.0, (
            f"CivilServant EUR 1,500 — net {net} outside plausible range"
        )

    def test_mid_gross_2500(self):
        net = compute_net_monthly(2500.0, "CivilServant", 1.0)
        assert 1700.0 <= net <= 2150.0, (
            f"CivilServant EUR 2,500 — net {net} outside plausible range"
        )

    def test_high_gross_6000(self):
        net = compute_net_monthly(6000.0, "CivilServant", 1.0)
        assert 3200.0 <= net <= 3950.0, (
            f"CivilServant EUR 6,000 — net {net} outside plausible range"
        )

    def test_civil_servant_above_employee(self):
        """At equal gross, civil servants pay 8.80% INPS vs 9.19% private —
        so net is strictly higher (modulo rounding)."""
        for gross in [1500.0, 2500.0, 4000.0, 6000.0]:
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_cs  = compute_net_monthly(gross, "CivilServant", 1.0)
            assert net_cs >= net_emp - 0.01, (
                f"At gross {gross}: CivilServant net {net_cs} should be ≥ "
                f"EmployeeSalary net {net_emp} (8.80% < 9.19% INPS)"
            )


# ─────────────────────────────────────────────────────────────────────────────
# 3. SelfEmployedIncome — low, mid, high gross
# ─────────────────────────────────────────────────────────────────────────────

class TestSelfEmployedIncome:
    """
    Italian self-employed (lavoratori autonomi) under Gestione Separata INPS
    pay 26.07% on professional income (25% IVS + 0.50% maternità/famiglia
    + 0.22% maternità + 0.35% ISCRO). They get the Art. 13 c. 5 detrazione
    (max EUR 1,265, much lower than the employee EUR 1,955) and are EXCLUDED
    from the bonus cuneo fiscale and ulteriore detrazione. Net take-home is
    therefore materially lower than employees at equivalent gross.

    Note: gross_monthly for SelfEmployedIncome is conceptually the reddito
    professionale NETTO delle spese (Italian tax law does not provide an
    automatic standard expense deduction; expenses must be itemized).
    """

    def test_low_gross_1500(self):
        """EUR 1,500/month — 26.07% INPS bites hard; minimum detrazione applies."""
        net = compute_net_monthly(1500.0, "SelfEmployedIncome", 1.0)
        assert 700.0 <= net <= 1200.0, (
            f"SelfEmployed EUR 1,500 — net {net} outside plausible range"
        )

    def test_mid_gross_3000(self):
        net = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert 1400.0 <= net <= 1900.0, (
            f"SelfEmployed EUR 3,000 — net {net} outside plausible range"
        )

    def test_high_gross_6000(self):
        """EUR 6,000/month — full 35% IRPEF bracket, no employee credits."""
        net = compute_net_monthly(6000.0, "SelfEmployedIncome", 1.0)
        assert 2700.0 <= net <= 3300.0, (
            f"SelfEmployed EUR 6,000 — net {net} outside plausible range"
        )

    def test_self_employed_lower_net_than_employee(self):
        """
        At equivalent gross, a self-employed person takes home less than an
        employee, due to higher INPS (26.07% vs 9.19%) and the absence of the
        bonus cuneo and ulteriore detrazione.
        """
        for gross in [2500.0, 4000.0, 6000.0]:
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_se  = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net_se < net_emp, (
                f"At gross {gross}: SelfEmployed net {net_se} should be "
                f"< EmployeeSalary net {net_emp}"
            )


# ─────────────────────────────────────────────────────────────────────────────
# 4. Edge cases — zero, negative, floor, monotone, net ≤ gross
# ─────────────────────────────────────────────────────────────────────────────

class TestEdgeCases:

    def test_zero_gross(self):
        """Zero gross income must return 0.0 without error."""
        for it in ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"]:
            assert compute_net_monthly(0.0, it, 1.0) == 0.0

    def test_negative_gross_treated_as_zero(self):
        """Negative gross is nonsensical; the engine clips at 0."""
        for it in ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"]:
            assert compute_net_monthly(-100.0, it, 1.0) == 0.0

    def test_floor_clamp_tiny_income(self):
        """For very low gross, net must be at least 40% of gross (engine floor)."""
        gross = 100.0
        for it in ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"]:
            net = compute_net_monthly(gross, it, 1.0)
            assert net >= gross * 0.40 - 0.01, (
                f"{it} at gross {gross}: net {net} below 40% floor"
            )

    def test_net_never_exceeds_gross_employee(self):
        for gross in [500.0, 1500.0, 3000.0, 7500.0, 15000.0, 50000.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net <= gross + 0.01, f"Net {net} exceeds gross {gross}"

    def test_net_never_exceeds_gross_civil_servant(self):
        for gross in [500.0, 1500.0, 3000.0, 7500.0, 15000.0, 50000.0]:
            net = compute_net_monthly(gross, "CivilServant", 1.0)
            assert net <= gross + 0.01, f"Net {net} exceeds gross {gross}"

    def test_net_never_exceeds_gross_self_employed(self):
        for gross in [500.0, 1500.0, 3000.0, 7500.0, 15000.0, 50000.0]:
            net = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net <= gross + 0.01, f"Net {net} exceeds gross {gross}"

    def test_monotonically_increasing_employee(self):
        """
        Higher gross must always produce higher or equal net for employees.

        Note: Italian law contains intentional discontinuities in Art. 13 c. 1
        TUIR at RC = 15,000 (employees: detrazione jumps UP), and the bonus
        cuneo has a cliff at RC = 20,000 (cliff partially compensated by the
        ulteriore detrazione of EUR 1,000 in (20k; 32k]). Both transitions
        preserve monotonicity of net pay.
        """
        prev_net = -1.0
        for gross in [500.0, 1000.0, 1300.0, 1500.0, 1800.0, 2200.0,
                      2800.0, 3500.0, 4500.0, 6000.0, 8000.0, 12000.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net >= prev_net - 0.01, (
                f"Net {net} < previous net {prev_net} (gross={gross}) — "
                f"monotonicity violated"
            )
            prev_net = net

    def test_monotonically_increasing_civil_servant(self):
        prev_net = -1.0
        for gross in [500.0, 1500.0, 2500.0, 3500.0, 5000.0, 8000.0, 12000.0]:
            net = compute_net_monthly(gross, "CivilServant", 1.0)
            assert net >= prev_net - 0.01, (
                f"Net {net} < previous net {prev_net} (gross={gross})"
            )
            prev_net = net

    def test_monotonically_increasing_self_employed(self):
        prev_net = -1.0
        for gross in [500.0, 1500.0, 3000.0, 5000.0, 8000.0, 12000.0]:
            net = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net >= prev_net - 0.01, (
                f"Net {net} < previous net {prev_net} (gross={gross})"
            )
            prev_net = net

    def test_fraction_of_time_scales_gross(self):
        """Half-time at EUR 4,000/month should equal full-time at EUR 2,000/month."""
        net_half  = compute_net_monthly(4000.0, "EmployeeSalary", 0.5)
        net_full  = compute_net_monthly(2000.0, "EmployeeSalary", 1.0)
        assert abs(net_half - net_full) < 0.01


# ─────────────────────────────────────────────────────────────────────────────
# 5. Type guard — unsupported income types raise ValueError
# ─────────────────────────────────────────────────────────────────────────────

class TestTypeGuard:

    def test_rent_existing_raises(self):
        with pytest.raises(ValueError, match="tax_engine_it only handles"):
            compute_net_monthly(2000.0, "RentExisting", 1.0)

    def test_management_fee_raises(self):
        with pytest.raises(ValueError):
            compute_net_monthly(4000.0, "ManagementFee", 1.0)

    def test_unsupported_type_employer_rate_raises(self):
        with pytest.raises(ValueError):
            get_employer_social_contribution_rate("Pensione")

    def test_case_insensitive_employee_salary(self):
        a = compute_net_monthly(2150.0, "employeesalary", 1.0)
        b = compute_net_monthly(2150.0, "EMPLOYEESALARY", 1.0)
        c = compute_net_monthly(2150.0, "EmployeeSalary", 1.0)
        assert a == b == c

    def test_case_insensitive_civil_servant(self):
        a = compute_net_monthly(2500.0, "civilservant", 1.0)
        b = compute_net_monthly(2500.0, "CIVILSERVANT", 1.0)
        c = compute_net_monthly(2500.0, "CivilServant", 1.0)
        assert a == b == c

    def test_case_insensitive_self_employed(self):
        a = compute_net_monthly(3000.0, "selfemployedincome", 1.0)
        b = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert a == b


# ─────────────────────────────────────────────────────────────────────────────
# 6. Breakdown helper internal consistency
# ─────────────────────────────────────────────────────────────────────────────

class TestBreakdown:

    def test_breakdown_consistent_with_compute(self):
        for gross, it in [
            (2150.0, "EmployeeSalary"),
            (3500.0, "EmployeeSalary"),
            (2500.0, "CivilServant"),
            (3000.0, "SelfEmployedIncome"),
        ]:
            b = breakdown(gross, it)
            expected_net = compute_net_monthly(gross, it, 1.0)
            assert b["net_monthly"] == expected_net

    def test_breakdown_fields_present(self):
        required_keys = {
            "gross_monthly", "income_type",
            "inps_monthly", "inps_annual",
            "imponibile_annual",
            "irpef_lorda_annual", "detrazione_annual",
            "irpef_netta_annual", "irpef_netta_monthly",
            "addizionali_annual",
            "bonus_cuneo_annual", "ulteriore_det_annual",
            "net_monthly", "effective_rate_pct",
        }
        b = breakdown(2150.0, "EmployeeSalary")
        assert required_keys.issubset(b.keys())

    def test_breakdown_inps_rate_employee(self):
        """For EmployeeSalary at EUR 4,000/mo (below prima fascia), INPS is 9.19%."""
        b = breakdown(4000.0, "EmployeeSalary")
        # annual gross 48,000 < prima fascia 55,448 → flat 9.19%
        expected_inps_annual = round(48_000.0 * 0.0919, 2)
        assert abs(b["inps_annual"] - expected_inps_annual) < 0.05

    def test_breakdown_inps_rate_civil_servant(self):
        """For CivilServant at EUR 4,000/mo, INPS is 8.80% (CTPS)."""
        b = breakdown(4000.0, "CivilServant")
        expected_inps_annual = round(48_000.0 * 0.0880, 2)
        assert abs(b["inps_annual"] - expected_inps_annual) < 0.05

    def test_breakdown_inps_rate_self_employed(self):
        """For SelfEmployed at EUR 4,000/mo, INPS is 26.07% (Gestione Separata)."""
        b = breakdown(4000.0, "SelfEmployedIncome")
        # annual 48,000 < massimale 120,607 → flat 26.07%
        expected_inps_annual = round(48_000.0 * 0.2607, 2)
        assert abs(b["inps_annual"] - expected_inps_annual) < 0.05

    def test_breakdown_bonus_cuneo_only_for_employees(self):
        """Bonus cuneo applies to employees only — never to self-employed."""
        b_se = breakdown(1500.0, "SelfEmployedIncome")
        assert b_se["bonus_cuneo_annual"] == 0.0

        # Employee at EUR 1,500/mo (RC ≈ 16,355) should receive bonus at 4.8%
        b_emp = breakdown(1500.0, "EmployeeSalary")
        assert b_emp["bonus_cuneo_annual"] > 0.0

    def test_breakdown_ulteriore_only_for_employees(self):
        """Ulteriore detrazione applies to employees only."""
        b_se = breakdown(2500.0, "SelfEmployedIncome")
        assert b_se["ulteriore_det_annual"] == 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 7. IRPEF bracket schedule unit tests
# ─────────────────────────────────────────────────────────────────────────────

class TestIrpefBrackets:

    def test_zero_taxable(self):
        assert _apply_irpef_brackets(0.0) == 0.0

    def test_negative_taxable(self):
        assert _apply_irpef_brackets(-1000.0) == 0.0

    def test_within_first_bracket(self):
        """EUR 10,000 taxable — fully in 23% bracket."""
        assert abs(_apply_irpef_brackets(10_000.0) - 10_000.0 * 0.23) < 0.01

    def test_at_first_bracket_boundary(self):
        """Exactly EUR 28,000 — only the 23% bracket applies."""
        expected = 28_000.0 * 0.23
        assert abs(_apply_irpef_brackets(28_000.0) - expected) < 0.01

    def test_spans_two_brackets(self):
        """EUR 40,000 — spans 23% and 35% brackets."""
        taxable = 40_000.0
        expected = (28_000.0 * 0.23) + ((40_000.0 - 28_000.0) * 0.35)
        assert abs(_apply_irpef_brackets(taxable) - expected) < 0.01

    def test_at_second_bracket_boundary(self):
        """Exactly EUR 50,000 — 23% and 35% bands fully exhausted."""
        expected = (28_000.0 * 0.23) + ((50_000.0 - 28_000.0) * 0.35)
        assert abs(_apply_irpef_brackets(50_000.0) - expected) < 0.01

    def test_spans_all_brackets(self):
        """EUR 75,000 — uses all three brackets."""
        taxable = 75_000.0
        expected = (
            28_000.0 * 0.23
            + (50_000.0 - 28_000.0) * 0.35
            + (75_000.0 - 50_000.0) * 0.43
        )
        assert abs(_apply_irpef_brackets(taxable) - expected) < 0.01


# ─────────────────────────────────────────────────────────────────────────────
# 8. Social contribution ceilings — prima fascia and massimale
# ─────────────────────────────────────────────────────────────────────────────

class TestSocialContribCeilings:
    """
    Two key boundaries for FPLD/CTPS:

      - Prima fascia retribuzione pensionabile: EUR 55,448 annual / EUR 4,621
        monthly. Above this, the employee pays an additional +1% IVS.

      - Massimale contributivo: EUR 120,607 annual (~EUR 10,050 monthly).
        Above this, no further INPS IVS is due (only IRPEF applies).
    """

    def test_below_prima_fascia(self):
        """Gross slightly below prima fascia — only base rate applies."""
        b = breakdown(4_500.0, "EmployeeSalary")  # 54,000 < 55,448
        expected = round(54_000.0 * 0.0919, 2)
        assert abs(b["inps_annual"] - expected) < 0.05

    def test_at_prima_fascia_boundary(self):
        """Gross at EUR 4,621/month → exactly EUR 55,452 annual,
        which is just above the EUR 55,448 prima fascia."""
        net_below = compute_net_monthly(4620.0, "EmployeeSalary", 1.0)
        net_at    = compute_net_monthly(4621.0, "EmployeeSalary", 1.0)
        net_above = compute_net_monthly(4700.0, "EmployeeSalary", 1.0)
        # All three should be positive and ordered
        assert net_below < net_at < net_above

    def test_above_prima_fascia_extra_one_percent(self):
        """Above prima fascia, the +1% IVS applies on the excess."""
        # Gross EUR 6,000/month → 72,000 annual; excess over 55,448 = 16,552
        # Expected INPS = 72,000 × 0.0919 + 16,552 × 0.01 = 6,616.80 + 165.52
        b = breakdown(6_000.0, "EmployeeSalary")
        excess = 72_000.0 - 55_448.0
        expected = round(72_000.0 * 0.0919 + excess * 0.01, 2)
        assert abs(b["inps_annual"] - expected) < 0.10

    def test_at_massimale(self):
        """At gross EUR 10,050/month (~120,600 annual, just below massimale),
        INPS is computed on the full gross."""
        b = breakdown(10_050.0, "EmployeeSalary")
        annual = 10_050.0 * 12  # 120,600 — below 120,607
        expected = round(
            annual * 0.0919 + (annual - 55_448.0) * 0.01, 2
        )
        assert abs(b["inps_annual"] - expected) < 0.10

    def test_above_massimale_employee(self):
        """Above EUR 120,607/year, no further INPS is due — IRPEF still applies."""
        # Gross EUR 12,000/mo → 144,000 annual, capped at 120,607
        b = breakdown(12_000.0, "EmployeeSalary")
        expected = round(
            120_607.0 * 0.0919 + (120_607.0 - 55_448.0) * 0.01, 2
        )
        assert abs(b["inps_annual"] - expected) < 0.10

    def test_above_massimale_self_employed(self):
        """Gestione Separata massimale 120,607 — same ceiling applies."""
        # Gross EUR 12,000/mo → 144,000 annual, capped at 120,607
        b = breakdown(12_000.0, "SelfEmployedIncome")
        expected = round(120_607.0 * 0.2607, 2)
        assert abs(b["inps_annual"] - expected) < 0.10


# ─────────────────────────────────────────────────────────────────────────────
# 9. Employer contribution rates
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployerRates:

    def test_employee_rate_private(self):
        rate = get_employer_social_contribution_rate("EmployeeSalary")
        assert rate == 0.30

    def test_employee_rate_civil_servant(self):
        rate = get_employer_social_contribution_rate("CivilServant")
        assert rate == 0.2420

    def test_employee_rate_self_employed_zero(self):
        rate = get_employer_social_contribution_rate("SelfEmployedIncome")
        assert rate == 0.0

    def test_employer_rate_case_insensitive(self):
        for s in ["employeesalary", "EmployeeSalary", "EMPLOYEESALARY"]:
            assert get_employer_social_contribution_rate(s) == 0.30


# ─────────────────────────────────────────────────────────────────────────────
# 10. Golden values — regression anchors
# ─────────────────────────────────────────────────────────────────────────────

class TestGoldenValues:
    """
    Deterministic golden values for the 2025 Italian tax parameters as
    implemented in this engine. These must remain stable across all future
    refactors. If they change, document why in the engine module docstring.

    Anchored to:
      - IRPEF 23/35/43% per L. 207/2024
      - INPS 9.19% / 8.80% / 26.07% per INPS Circ. 26/2025 and 27/2025
      - Addizionali regionale 1.73% + comunale 0.80% (engine defaults)
      - Bonus cuneo, ulteriore detrazione, no trattamento integrativo
      - 12 mensilità annualisation convention
    """

    def test_employee_2500_golden(self):
        """EUR 2,500/month EmployeeSalary → net EUR 1,944.35 (2025)."""
        net = compute_net_monthly(2500.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(1944.35, abs=0.05)

    def test_employee_3500_golden(self):
        """EUR 3,500/month EmployeeSalary → net EUR 2,370.69 (2025)."""
        net = compute_net_monthly(3500.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(2370.69, abs=0.05)

    def test_civil_servant_2500_golden(self):
        """EUR 2,500/month CivilServant → net EUR 1,950.71 (2025)."""
        net = compute_net_monthly(2500.0, "CivilServant", 1.0)
        assert net == pytest.approx(1950.71, abs=0.05)

    def test_self_employed_3000_golden(self):
        """EUR 3,000/month SelfEmployedIncome → net EUR 1,697.26 (2025)."""
        net = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(1697.26, abs=0.05)


# ─────────────────────────────────────────────────────────────────────────────
# 11. Relative ordering across income types
# ─────────────────────────────────────────────────────────────────────────────

class TestRelativeOrdering:
    """
    Cross-type plausibility:
      civil servant net ≥ employee net  (8.80% < 9.19% INPS)
      employee net      > self-employed net  (26.07% INPS + no bonus/ulteriore)
    These orderings must hold across a range of gross values.
    """

    def test_civil_servant_ge_employee(self):
        for gross in [1500.0, 2500.0, 3500.0, 5000.0, 7500.0, 10000.0]:
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_cs  = compute_net_monthly(gross, "CivilServant", 1.0)
            assert net_cs >= net_emp - 0.01, (
                f"At gross {gross}: CivilServant {net_cs} < EmployeeSalary {net_emp}"
            )

    def test_employee_gt_self_employed(self):
        for gross in [1500.0, 2500.0, 3500.0, 5000.0, 7500.0, 10000.0]:
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_se  = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net_emp > net_se, (
                f"At gross {gross}: EmployeeSalary {net_emp} should be > "
                f"SelfEmployed {net_se}"
            )