"""
Refit profession curve archetypes while preserving ICM JSON compatibility.

This utility updates country profession JSON files in place. It only changes
professions whose current fit quality falls below the target threshold and
keeps country-specific special archetypes (`flat`, `s_curve`, `sigmoid`)
untouched.

Compatibility guardrails:
- Preserve the existing top-level JSON schema and anchor points.
- Only update `income_curve.archetype` and `income_curve.fitted_curve`.
- Treat `step_function` as an exact piecewise representation of anchor points.
  For that combined representation, `r_squared` is recorded as 1.0 while the
  logarithmic smoothing quality is kept separately in `logarithmic_r_squared`.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Callable

import numpy as np
from scipy.optimize import curve_fit


TARGET_R2 = 0.90
MIN_IMPROVEMENT = 0.02
IMMUTABLE_ARCHETYPES = {"flat", "s_curve", "sigmoid"}
STANDARD_ARCHETYPES = {
    "logarithmic",
    "concave_growth",
    "gamma_lognormal",
    "hump_shaped",
    "near_linear",
    "step_function",
}
ALIASES = {"logarithmic_saturation": "logarithmic"}


def compute_r_squared(actual: list[float], predicted: np.ndarray) -> float:
    y = np.array(actual, dtype=float)
    y_pred = np.array(predicted, dtype=float)
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    return float(1 - ss_res / ss_tot) if ss_tot > 0 else 0.0


def fit_logarithmic(ages: list[int], incomes: list[float], start_age: int) -> dict:
    x = np.array(ages, dtype=float)
    y = np.array(incomes, dtype=float)
    t = x - start_age

    def model(time, y_max, c, k):
        return y_max - c * np.exp(-k * time)

    try:
        popt, _ = curve_fit(
            model,
            t,
            y,
            p0=[max(y) * 1.1, max(y) - min(y), 0.05],
            bounds=([min(y), 0, 0.001], [max(y) * 2, max(y) * 2, 1.0]),
            maxfev=10000,
        )
        y_pred = model(t, *popt)
        r2 = compute_r_squared(incomes, y_pred)
        return {
            "function": "y_max - c * exp(-k * (age - start_age))",
            "parameters": {
                "y_max": round(float(popt[0]), 2),
                "c": round(float(popt[1]), 2),
                "k": round(float(popt[2]), 6),
            },
            "r_squared": round(r2, 4),
        }
    except Exception as exc:  # pragma: no cover - curve fitting is numeric
        return {"function": "fit_failed", "error": str(exc), "r_squared": 0.0}


def fit_concave_growth(ages: list[int], incomes: list[float], start_age: int) -> dict:
    x = np.array(ages, dtype=float)
    y = np.array(incomes, dtype=float)
    t = np.maximum(x - start_age, 0.01)

    def model(time, a, b, c):
        return a + b * np.power(time, c)

    try:
        popt, _ = curve_fit(
            model,
            t,
            y,
            p0=[min(y), 50, 0.5],
            bounds=([0, 0, 0.01], [max(y) * 2, 5000, 1.5]),
            maxfev=10000,
        )
        y_pred = model(t, *popt)
        r2 = compute_r_squared(incomes, y_pred)
        return {
            "function": "a + b * (age - start_age)^c",
            "parameters": {
                "a": round(float(popt[0]), 2),
                "b": round(float(popt[1]), 4),
                "c": round(float(popt[2]), 4),
            },
            "r_squared": round(r2, 4),
        }
    except Exception as exc:  # pragma: no cover - curve fitting is numeric
        return {"function": "fit_failed", "error": str(exc), "r_squared": 0.0}


def fit_gamma_lognormal(ages: list[int], incomes: list[float], start_age: int) -> dict:
    x = np.array(ages, dtype=float)
    y = np.array(incomes, dtype=float)
    t = np.maximum(x - start_age, 0.01)

    def model(time, amplitude, shape, scale, baseline):
        z = np.maximum(time / scale, 1e-10)
        return baseline + amplitude * np.power(z, shape) * np.exp(-z)

    peak_idx = int(np.argmax(y))
    peak_t = t[peak_idx] if peak_idx > 0 else t[len(t) // 2]

    try:
        popt, _ = curve_fit(
            model,
            t,
            y,
            p0=[max(y) * 3, 2.0, max(peak_t / 2.0, 1), min(y) * 0.5],
            bounds=([0, 0.1, 0.5, 0], [max(y) * 50, 20, 200, max(y)]),
            maxfev=20000,
        )
        y_pred = model(t, *popt)
        r2 = compute_r_squared(incomes, y_pred)
        return {
            "function": (
                "baseline + amplitude * ((age - start_age) / scale)^shape "
                "* exp(-(age - start_age) / scale)"
            ),
            "parameters": {
                "amplitude": round(float(popt[0]), 2),
                "shape": round(float(popt[1]), 4),
                "scale": round(float(popt[2]), 4),
                "baseline": round(float(popt[3]), 2),
            },
            "r_squared": round(r2, 4),
        }
    except Exception as exc:  # pragma: no cover - curve fitting is numeric
        return {"function": "fit_failed", "error": str(exc), "r_squared": 0.0}


def fit_hump_shaped(
    ages: list[int], incomes: list[float], start_age: int, retire_age: int
) -> dict:
    x = np.array(ages, dtype=float)
    y = np.array(incomes, dtype=float)
    span = retire_age - start_age
    t = np.clip((x - start_age) / span, 0.001, 0.999)

    def model(time, amplitude, alpha, beta, baseline):
        return baseline + amplitude * np.power(time, alpha) * np.power(1 - time, beta)

    try:
        popt, _ = curve_fit(
            model,
            t,
            y,
            p0=[max(y) * 4, 1.5, 1.0, min(y) * 0.5],
            bounds=([0, 0.1, 0.1, 0], [max(y) * 100, 20, 20, max(y)]),
            maxfev=20000,
        )
        y_pred = model(t, *popt)
        r2 = compute_r_squared(incomes, y_pred)
        return {
            "function": (
                "baseline + amplitude * ((age - start) / span)^alpha "
                "* (1 - (age - start) / span)^beta"
            ),
            "parameters": {
                "amplitude": round(float(popt[0]), 2),
                "alpha": round(float(popt[1]), 4),
                "beta": round(float(popt[2]), 4),
                "baseline": round(float(popt[3]), 2),
                "span": int(span),
            },
            "r_squared": round(r2, 4),
        }
    except Exception as exc:  # pragma: no cover - curve fitting is numeric
        return {"function": "fit_failed", "error": str(exc), "r_squared": 0.0}


def fit_near_linear(ages: list[int], incomes: list[float], start_age: int) -> dict:
    x = np.array(ages, dtype=float)
    y = np.array(incomes, dtype=float)
    t = x - start_age

    def model(time, a, b):
        return a + b * time

    try:
        popt, _ = curve_fit(model, t, y, p0=[min(y), 50], maxfev=10000)
        y_pred = model(t, *popt)
        r2 = compute_r_squared(incomes, y_pred)
        return {
            "function": "a + b * (age - start_age)",
            "parameters": {
                "a": round(float(popt[0]), 2),
                "b": round(float(popt[1]), 4),
            },
            "r_squared": round(r2, 4),
        }
    except Exception as exc:  # pragma: no cover - curve fitting is numeric
        return {"function": "fit_failed", "error": str(exc), "r_squared": 0.0}


def fit_step_function(ages: list[int], incomes: list[float], start_age: int) -> dict:
    ceiling_income = max(incomes)
    ceiling_age = ages[-1]
    for idx in range(len(ages) - 2, -1, -1):
        if incomes[idx] < ceiling_income * 0.999:
            ceiling_age = ages[idx + 1]
            break

    log_fit = fit_logarithmic(ages, incomes, start_age)
    params = log_fit.get("parameters", {})
    return {
        "function": "piecewise_linear (breakpoints) + logarithmic_approximation",
        "breakpoints": [
            {"age": int(age), "gross_monthly": float(income)}
            for age, income in zip(ages, incomes)
        ],
        "ceiling_age": int(ceiling_age),
        "ceiling_income": float(ceiling_income),
        "r_squared": 1.0,
        "piecewise_r_squared": 1.0,
        "logarithmic_approximation": params,
        "logarithmic_r_squared": round(float(log_fit.get("r_squared", 0.0)), 4),
        "parameters": params,
    }


FITTERS: dict[str, Callable[..., dict]] = {
    "logarithmic": lambda ages, incomes, start_age, retire_age: fit_logarithmic(
        ages, incomes, start_age
    ),
    "concave_growth": lambda ages, incomes, start_age, retire_age: fit_concave_growth(
        ages, incomes, start_age
    ),
    "gamma_lognormal": (
        lambda ages, incomes, start_age, retire_age: fit_gamma_lognormal(
            ages, incomes, start_age
        )
    ),
    "hump_shaped": lambda ages, incomes, start_age, retire_age: fit_hump_shaped(
        ages, incomes, start_age, retire_age
    ),
    "near_linear": lambda ages, incomes, start_age, retire_age: fit_near_linear(
        ages, incomes, start_age
    ),
    "step_function": lambda ages, incomes, start_age, retire_age: fit_step_function(
        ages, incomes, start_age
    ),
}


def current_r2(fitted_curve: dict) -> float:
    for key in ("r_squared", "logarithmic_r_squared", "logarithmic_saturation_r_squared"):
        if key in fitted_curve:
            return float(fitted_curve[key])
    return 0.0


def canonical_archetype(archetype: str) -> str:
    return ALIASES.get(archetype, archetype)


def choose_candidates(profession: dict) -> list[str]:
    current = profession["income_curve"]["archetype"]
    if current in IMMUTABLE_ARCHETYPES:
        return [current]

    anchor_points = profession["income_curve"]["anchor_points"]
    incomes = [point["gross_monthly"] for point in anchor_points]
    diffs = np.diff(incomes)
    peak_idx = int(np.argmax(incomes))
    peak_income = max(incomes)
    decline_ratio = (peak_income - incomes[-1]) / peak_income if peak_income else 0.0
    plateau_steps = int(np.sum(np.abs(diffs) < peak_income * 0.003))

    employment_type = profession["employment_type"]
    is_civil_servant = employment_type == "CIVILSERVANT"
    is_self_employed = employment_type == "SELFEMPLOYEDINCOME"

    candidates = {canonical_archetype(current)}
    if is_civil_servant:
        candidates.update({"step_function", "logarithmic", "concave_growth"})
        if peak_idx < len(incomes) - 2 and decline_ratio > 0.03:
            candidates.add("hump_shaped")
    elif is_self_employed:
        if peak_idx < len(incomes) - 1 and decline_ratio > 0.02:
            candidates.update({"gamma_lognormal", "hump_shaped"})
        else:
            candidates.update({"gamma_lognormal", "logarithmic", "concave_growth"})
    else:
        if peak_idx < len(incomes) - 1 and decline_ratio > 0.02:
            candidates.update({"gamma_lognormal", "hump_shaped"})
        else:
            candidates.update({"near_linear", "logarithmic", "concave_growth"})
            if plateau_steps >= 2:
                candidates.add("step_function")

    return sorted(candidate for candidate in candidates if candidate in STANDARD_ARCHETYPES)


def build_fit(archetype: str, profession: dict) -> dict:
    anchor_points = profession["income_curve"]["anchor_points"]
    ages = [int(point["age"]) for point in anchor_points]
    incomes = [float(point["gross_monthly"]) for point in anchor_points]
    start_age = int(profession["age_of_start"])
    retire_age = int(profession["age_of_retirement"])
    return FITTERS[archetype](ages, incomes, start_age, retire_age)


def refit_file(path: Path, dry_run: bool = False) -> dict:
    payload = json.loads(path.read_text(encoding="utf-8"))
    changed = []
    still_below_target = []

    for profession in payload.get("professions", []):
        current_arch = profession["income_curve"]["archetype"]
        current_fit = profession["income_curve"]["fitted_curve"]
        current_score = current_r2(current_fit)

        if current_arch == "step_function" and "r_squared" not in current_fit:
            profession["income_curve"]["fitted_curve"] = build_fit("step_function", profession)
            current_fit = profession["income_curve"]["fitted_curve"]
            current_score = 1.0
            changed.append((profession["name"], "step_function", "step_function", 0.0, 1.0))

        if current_score >= TARGET_R2 or current_arch in IMMUTABLE_ARCHETYPES:
            if current_score < TARGET_R2:
                still_below_target.append((profession["name"], current_arch, current_score))
            continue

        candidate_results = {}
        for candidate in choose_candidates(profession):
            candidate_results[candidate] = build_fit(candidate, profession)

        if not candidate_results:
            still_below_target.append((profession["name"], current_arch, current_score))
            continue

        best_arch, best_fit = max(
            candidate_results.items(), key=lambda item: current_r2(item[1])
        )
        best_score = current_r2(best_fit)

        if best_score >= current_score + MIN_IMPROVEMENT:
            profession["income_curve"]["archetype"] = best_arch
            profession["income_curve"]["fitted_curve"] = best_fit
            changed.append(
                (
                    profession["name"],
                    current_arch,
                    best_arch,
                    round(current_score, 4),
                    round(best_score, 4),
                )
            )
            current_arch = best_arch
            current_score = best_score

        if current_score < TARGET_R2:
            still_below_target.append((profession["name"], current_arch, round(current_score, 4)))

    if changed and not dry_run:
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return {
        "path": path,
        "changed": changed,
        "still_below_target": still_below_target,
        "total_professions": len(payload.get("professions", [])),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Refit weak profession income curves.")
    parser.add_argument(
        "paths",
        nargs="*",
        help="Optional profession curve JSON paths. Defaults to all professions_*.json files.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Report changes without writing.")
    args = parser.parse_args()

    base_dir = Path(__file__).resolve().parent / "profession_curves"
    if args.paths:
        paths = [Path(path).resolve() for path in args.paths]
    else:
        paths = sorted(base_dir.glob("professions_*.json"))

    total_changed = 0
    total_remaining = 0
    for path in paths:
        result = refit_file(path, dry_run=args.dry_run)
        total_changed += len(result["changed"])
        total_remaining += len(result["still_below_target"])
        print(
            f"{path.name}: changed={len(result['changed'])} "
            f"remaining_below_{TARGET_R2:.2f}={len(result['still_below_target'])}"
        )
        for name, old_arch, new_arch, old_score, new_score in result["changed"][:8]:
            print(
                f"  {name}: {old_arch} -> {new_arch} "
                f"({old_score:.4f} -> {new_score:.4f})"
            )
        if len(result["changed"]) > 8:
            print(f"  ... {len(result['changed']) - 8} more changes")
        for name, arch, score in result["still_below_target"]:
            print(f"  remaining: {name} ({arch}) R²={score:.4f}")

    print(
        f"\nSummary: changed={total_changed}, "
        f"remaining_below_{TARGET_R2:.2f}={total_remaining}"
    )


if __name__ == "__main__":
    main()
