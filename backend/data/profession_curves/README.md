# Profession Curve Data

This directory contains the production profession income curve datasets used by the ICM country-aware profession engine.

## Runtime contract

- The simulator evaluates profession income from `income_curve.anchor_points`.
- Archetype labels and `fitted_curve` metadata are descriptive and calibration-oriented.
- Changing `fitted_curve` does not change runtime interpolation as long as `anchor_points` stay intact.

See [profession_curve_engine.py](C:\Users\Nicolas User\Desktop\Intertemporal Capital Model (ICM)\icm\backend\engines\profession_curve_engine.py) for the runtime behavior.

## Current fit conventions

- `r_squared` is the fit-quality metric for the stored archetype formula.
- For `step_function`, the exact piecewise breakpoint representation is now treated as the primary fit.
- `step_function` entries may therefore contain:
  - `r_squared: 1.0`
  - `piecewise_r_squared: 1.0`
  - `logarithmic_r_squared` for the smooth approximation used only as metadata
- Older country files may still use `logarithmic_r_squared` or `logarithmic_saturation_r_squared` without `piecewise_r_squared`.

## Archetypes in production data

The core shared archetypes are:

- `logarithmic`
- `concave_growth`
- `gamma_lognormal`
- `hump_shaped`
- `near_linear`
- `step_function`

Some country datasets also contain country-specific legacy or special-case archetypes that should be preserved unless intentionally migrated:

- `logarithmic_saturation`
- `s_curve`
- `sigmoid`
- `flat`

## Refit workflow

Use [refit_profession_curves.py](C:\Users\Nicolas User\Desktop\Intertemporal Capital Model (ICM)\icm\backend\data\refit_profession_curves.py) to improve weak fits while preserving schema compatibility.

Typical usage:

```powershell
python icm/backend/data/refit_profession_curves.py --dry-run
python icm/backend/data/refit_profession_curves.py
```

The script:

- only targets weak fits below the configured threshold
- preserves immutable special archetypes such as `flat`, `s_curve`, and `sigmoid`
- keeps the JSON schema stable
- updates only `income_curve.archetype` and `income_curve.fitted_curve`

## Status after the latest refit

The current JSON datasets have been refit so that every country file has `0` professions below `R² < 0.90` using the stored fit metric.
