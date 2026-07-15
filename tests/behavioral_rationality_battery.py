"""
behavioral_rationality_battery.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Economic rationality battery — probes a RUNNING ICM server with synthetic
clients and checks that model outputs move the way economics demands.

NOT collected by pytest (no test_ prefix, needs a live server). Run manually:

    # start the server first (ICM_API_KEY set), then:
    python tests/behavioral_rationality_battery.py

First run: 2026-07-12, 21/21 passed. Anomaly log from probe development, so
future readers don't re-fight settled questions:
  - rent=0 + FTB means IMPUTED rent, not zero rent — imputed delta must sit
    within the stated-rent band, not below it (P4b).
  - Profession comparison at an identical career-start anchor is economically
    naive: capped pensions + income-scaled consumption + progressive tax make
    a doctor anchored at a warehouse wage die POORER (coherent, verified).
    Compare at each profession's own suggested anchor (P6).
  - A missing AtEventDeath label (e.g. Norway) is by design: when death
    coincides with the final snapshot the final Before/After row absorbs it
    (see _wealth_label_hint in app.py). death() below mirrors that.
  - Optimal-rate sensitivity to roe_target is tiny (~2bp per 8ppt): score-
    based ROE on the placeholder ScoreRescaleDivisor is very steep in rate.
    Known calibration gap, not a bisection defect (pricingMeta brackets are
    genuine). Orderings meaningful; absolute levels await back-test.
"""
import json
import math
import os
import sys
import urllib.error
import urllib.request

BASE = os.environ.get("ICM_BATTERY_URL", "http://localhost:5000")
KEY  = os.environ.get("ICM_API_KEY", "")


def post(path, body):
    req = urllib.request.Request(
        f"{BASE}{path}", data=json.dumps(body).encode(), method="POST",
        headers={"Content-Type": "application/json", "X-API-Key": KEY})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.load(e)


def client(**kw):
    b = {
        "birthDate": "1988-06-15", "gender": "Male", "country": "BE",
        "dependants": 0, "dependantEvents": [],
        "incomeList": [{"type": "EmployeeSalary",
                        "profession": "Employee Private Sector (aggregate)",
                        "amount": 3000, "fractionOfTime": 1.0}],
        "primaryCurrentBal": 5000, "primarySavingsBal": 20000, "primaryInvestBal": 10000,
        "primaryCreditBal": 0, "primaryCreditRate": 0.03,
        "primaryCreditHolders": 1, "primaryCreditMonths": 240,
        "elsSavingsBal": 0, "elsInvestmentBal": 0, "elsCreditBal": 0,
        "elsCreditRate": 0.05, "elsCreditMonths": 99999,
        "hasProject": True, "projectCredit": 200000, "projectOwnFunds": 40000,
        "projectRate": 0.031, "projectMonths": 300, "projectRentFuture": 0,
        "currentMonthlyRent": 800, "borrowerType": "FTB",
    }
    inc = kw.pop("income", None)
    if inc:
        b["incomeList"][0]["amount"] = inc
    prof = kw.pop("profession", None)
    if prof:
        b["incomeList"][0]["profession"] = prof
    b.update(kw)
    return b


def death(sim, arr="wealthAfter"):
    """Wealth at death: explicit EventDeath row, else the final row
    (API semantics: a final Before/After row doubles as Death/End)."""
    rows = sim[arr]
    for e in rows:
        if "EventDeath" in e["label"]:
            return e["net"]
    return rows[-1]["net"]


def main():
    results, fails = [], []

    def check(name, cond, detail=""):
        results.append((name, cond))
        if not cond:
            fails.append((name, detail))
        print(f"{'PASS' if cond else 'FAIL'}  {name}  {detail}")

    inc_ = lambda xs: all(a < b for a, b in zip(xs, xs[1:]))
    dec_ = lambda xs: all(a > b for a, b in zip(xs, xs[1:]))

    sims = [post("/simulate", client(income=i))[1] for i in (2000, 3000, 4000, 5000)]
    check("P1a income up => wealth@death up", inc_([death(s) for s in sims]))
    check("P1b income up => CLV up", inc_([s["after"]["clvScore"] for s in sims]))

    sims = [post("/simulate", client(dependants=d))[1] for d in (0, 1, 2, 3)]
    check("P2 dependants up => wealth down", dec_([death(s) for s in sims]))

    sims = [post("/simulate", client(projectRate=r))[1] for r in (0.02, 0.03, 0.04, 0.05)]
    check("P3a rate up => client delta down", dec_([s["wealthDelta"] for s in sims]))
    check("P3b rate up => bank CLV up", inc_([s["after"]["clvScore"] for s in sims]))

    stated = [post("/simulate", client(currentMonthlyRent=r))[1]["wealthDelta"]
              for r in (500, 1000, 1500)]
    imputed = post("/simulate", client(currentMonthlyRent=0))[1]["wealthDelta"]
    check("P4a stated rent up => delta up", inc_(stated))
    check("P4b imputed FTB rent within stated band", stated[0] < imputed < stated[1])

    _, s1 = post("/simulate", client(projectCredit=250000, projectOwnFunds=25000))
    _, s2 = post("/simulate", client(projectCredit=150000, projectOwnFunds=125000))
    check("P5 less credit (same purchase) => delta up", s2["wealthDelta"] > s1["wealthDelta"])

    _, params = post("/simulate", client())  # warm; then fetch parameters
    pget = urllib.request.urlopen(f"{BASE}/parameters?country=BE")
    sugg = {p["name"]: p.get("incomeAtStart") for p in json.load(pget)["professions"]}
    order = ["Warehouse Worker", "Mechanical Engineer", "Specialist Doctor"]
    w = [death(post("/simulate", client(profession=p, income=sugg[p]))[1], "wealthBefore")
         for p in order]
    check("P6 profession dominance at realistic anchors", inc_(w))

    full = death(post("/simulate", client())[1], "wealthBefore")
    half_client = client()
    half_client["incomeList"][0]["fractionOfTime"] = 0.5
    half = death(post("/simulate", half_client)[1], "wealthBefore")
    check("P7 part-time 0.5 => less wealth", half < full)

    check("P8 BTL delta < FTB delta",
          post("/simulate", client(borrowerType="BTL"))[1]["wealthDelta"] <
          post("/simulate", client(borrowerType="FTB"))[1]["wealthDelta"])

    a = post("/simulate", client())[1]
    b = post("/simulate", client())[1]
    check("P9 determinism", json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True))

    bad = []
    for cc in ["BE", "NL", "DE", "FR", "LU", "DK", "GB", "SE", "NO", "AT", "CH"]:
        code, s = post("/simulate", client(country=cc))
        ok = code == 200 and all(math.isfinite(x) for x in
                                 (s["wealthDelta"], s["after"]["clvScore"], death(s)))
        if not ok:
            bad.append(cc)
    check("P10 all 11 countries sane & finite", not bad, f"bad={bad}" if bad else "11/11")

    rates = []
    for tgt in (0.10, 0.14, 0.18):
        _, pr = post("/price", {**client(), "roe_target": tgt})
        rates.append((pr["converged"], pr["optimal_rate_per_year"]))
    check("P11a pricing converges at all targets", all(r[0] for r in rates))
    check("P11b ROE target up => optimal rate up", inc_([r[1] for r in rates]))

    check("P12a age 25.0 accepted", post("/simulate", client(birthDate="2001-07-01"))[0] == 200)
    c24, e24 = post("/simulate", client(birthDate="2002-07-13"))
    check("P12b age <25 cleanly refused", c24 == 400 and "errors" in e24)

    _, sc = post("/simulate/scenarios", client())
    dv = [death({"wealthAfter": sc[k]["wealthAfter"]})
          for k in ("optimistic", "base", "pessimistic")]
    check("P13 scenario ordering opt >= base >= pess", dv[0] >= dv[1] >= dv[2])

    _, h1 = post("/simulate", client(primaryCreditBal=150000, primaryCreditHolders=1, hasProject=False))
    _, h2 = post("/simulate", client(primaryCreditBal=150000, primaryCreditHolders=2, hasProject=False))
    check("P14 co-holder split reduces burden",
          death(h2, "wealthBefore") > death(h1, "wealthBefore"))

    _, gm = post("/simulate", client(gender="Male"))
    _, gf = post("/simulate", client(gender="Female"))
    check("P15 gender changes simulation (life tables)", json.dumps(gm) != json.dumps(gf))

    _, x1 = post("/simulate", client(income=50000))
    _, x2 = post("/simulate", client(income=500))
    check("P16 extreme incomes finite",
          all(math.isfinite(v) for v in (x1["wealthDelta"], x2["wealthDelta"])))

    n_ok = sum(1 for _, ok in results if ok)
    print(f"\n{'=' * 62}\nBATTERY: {n_ok}/{len(results)} passed")
    for n, d in fails:
        print("  FAILED:", n, d)
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
