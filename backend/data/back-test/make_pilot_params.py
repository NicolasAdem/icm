#!/usr/bin/env python3
"""
make_pilot_params.py — derive a pilot/backtest parameter file from the
shipped config, without ever editing the shipped config.

Why this exists: the shipped config/parameters.json must keep
OwnerOccupiedImputedRentEnabled=false (goldens are pinned to it; guarded
by test_shipped_config_has_flag_disabled). A pilot run needs the flag on,
plus per-bank overrides. Maintaining a second hand-edited parameters file
would drift. This script derives the pilot file fresh from the shipped
one, applying only named, auditable overrides — so a pilot config is a
COMMAND, not a fork.

Usage
-----
  # Standard pilot config (rent correction on, everything else shipped):
  python make_pilot_params.py --out pilot/parameters.json

  # With the partner bank's transfer pricing (handover item C9):
  python make_pilot_params.py --out pilot/parameters.json \
      --set MortgageTransferSpreadVsRate=-0.012 \
      --set DepositTransferAnchor=0.0295

  # Sensitivity variant:
  python make_pilot_params.py --out pilot/p_445.json \
      --set OwnerOccupiedImputedRentMultiplier=445

The countries/ directory is symlinked (or copied on platforms without
symlinks) next to the output so backtest_runner's relative resolution
works unchanged.

Every derived file carries a _pilot_provenance block recording the source
file, the overrides applied, and the timestamp — so any number a partner
ever sees can be traced to a shipped config plus a named override list.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ICM = next((p for p in [_HERE, *_HERE.parents] if (p / "app.py").exists()),
            _HERE)
_SHIPPED = _ICM / "config" / "parameters.json"
_COUNTRIES = _ICM / "config" / "countries"


def _coerce(raw: str):
    low = raw.strip().lower()
    if low in ("true", "false"):
        return low == "true"
    if low in ("null", "none"):
        return None
    try:
        return int(raw)
    except ValueError:
        pass
    try:
        return float(raw)
    except ValueError:
        return raw


def build(out_path: Path, overrides: dict, source: Path = _SHIPPED) -> dict:
    params = json.loads(source.read_text(encoding="utf-8"))

    # The one non-negotiable pilot default (audit doc §7). Explicit
    # override can still switch it off for A/B runs.
    applied = {"OwnerOccupiedImputedRentEnabled": True}
    applied.update(overrides)

    unknown = [k for k in overrides if k not in params]
    for k, v in applied.items():
        params[k] = v

    params["_pilot_provenance"] = {
        "derived_from": str(source),
        "derived_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "overrides": applied,
        "unknown_keys_added": unknown,
        "note": "Derived pilot config — never hand-edit; re-run "
                "make_pilot_params.py with a changed override list instead.",
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(params, indent=2, ensure_ascii=False),
                        encoding="utf-8")

    # Make countries/ resolvable next to the output (runner convention).
    dst = out_path.parent / "countries"
    if not dst.exists():
        try:
            dst.symlink_to(_COUNTRIES, target_is_directory=True)
        except (OSError, NotImplementedError):
            shutil.copytree(_COUNTRIES, dst)

    return {"out": str(out_path), "overrides": applied, "unknown": unknown}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Derive a pilot parameters file")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE",
                    help="override a parameter (repeatable)")
    ap.add_argument("--source", type=Path, default=_SHIPPED)
    args = ap.parse_args(argv)

    overrides = {}
    for item in args.set:
        if "=" not in item:
            print(f"ERROR: --set expects KEY=VALUE, got {item!r}")
            return 1
        k, _, v = item.partition("=")
        overrides[k.strip()] = _coerce(v)

    result = build(args.out, overrides, args.source)
    print(f"Pilot config written: {result['out']}")
    for k, v in result["overrides"].items():
        print(f"  {k} = {v!r}")
    if result["unknown"]:
        print(f"  WARNING: keys not present in the shipped config (typo?): "
              f"{result['unknown']}")
    print(f"Run:  python backtest_runner.py --mode backtest "
          f"--csv <partner.csv> --params {result['out']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
