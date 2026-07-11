#!/usr/bin/env python3
"""
epsilon-zero mapping script: Hypotheekwinkel broker export (xlsx) -> ICM DataSpec CSV.

Two output modes:
  --real-only   : maps only fields genuinely present in the export. Running
                  intake_validator on this output documents the true field gap
                  (expected verdict: BLOCKED on E2 - no date_of_birth).
  --synth-fill  : additionally fills the missing identity/income fields with
                  DETERMINISTIC, SEEDED, CLEARLY-SYNTHETIC values so the rest
                  of the pipeline (make_pilot_params, backtest_runner) can be
                  exercised. THE FILLED FIELDS ARE NOT DATA. Never present any
                  number produced from a synth-fill run as a model finding.

Deal filter (pinned 2026-07-11, epsilon-zero): rows with an Aktedatum (deed
executed) AND Type == 'HL' (first-lien mortgage). This yields 4,147 of 8,674
rows; the May-2026 integration memo's 3,930 used an additional undocumented
filter (~217 gap) - resolve filter definitions with the partner in the E/W
call of any real pilot.

Known mapping caveats:
  - mortgage_own_funds is DERIVED from Quotiteit (LTV) as value - credit,
    which is total equity, NOT the DataSpec's "cash contributed" semantics.
    real-only mode leaves the derivation raw (expect W7 on low-LTV deals);
    synth-fill caps it at 25% of credit. A real pilot requests the field.
  - Vintage here is 2024-2026; the back-test window is 2016-2019. Plumbing
    rehearsal only.
Usage:
  python3 ezero_map_hypotheekwinkel.py --xlsx all_files_15_.xlsx --out out.csv [--synth-fill] [--slice20 slice.csv]
"""
import argparse, csv, datetime, hashlib, sys

NBB_MAP = {'Eigen bewoning - First Time Buyer': 'FTB',
           'Eigen bewoning - Other': 'OTHER',
           'Buy to Let': 'BTL',
           'Buiten circulaire': ''}

def h(cid, salt):
    return int(hashlib.sha256(f"{cid}:{salt}".encode()).hexdigest()[:8], 16) / 0xFFFFFFFF

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--xlsx', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--synth-fill', action='store_true')
    ap.add_argument('--slice20', help='also write a 20-row stratified dry-run slice')
    a = ap.parse_args()

    import openpyxl
    ws = openpyxl.load_workbook(a.xlsx, read_only=True, data_only=True)['Worksheet']
    rows = list(ws.iter_rows(values_only=True))
    ix = {str(hh): i for i, hh in enumerate(rows[0])}

    out, dropped = [], []
    for n, row in enumerate(rows[1:], 1):
        akte = row[ix['Aktedatum']]
        if not isinstance(akte, datetime.datetime) or str(row[ix['Type']]) != 'HL':
            continue
        try:
            amount = float(row[ix['Kredietbedrag']]); rate = float(row[ix['Rentevoet']])
            months = int(float(row[ix['Looptijd']]))
            ltv = row[ix['Quotiteit']]; ltv = float(ltv) if ltv not in (None, '') else None
        except (TypeError, ValueError):
            dropped.append((n, 'unparseable numerics')); continue
        if a.synth_fill and months <= 0:
            dropped.append((n, f'Looptijd {months}')); continue
        own = round(amount * (100.0 / ltv - 1.0), 2) if ltv and ltv > 0 else ''
        r = {'client_id': f'HW{n:05d}', 'date_of_birth': '', 'gender': '',
             'profession': '', 'income_type': '', 'gross_monthly_income': '',
             'country': 'BE', 'origination_date': akte.date().isoformat(),
             'mortgage_amount': amount, 'mortgage_own_funds': own,
             'mortgage_rate': rate, 'mortgage_months': months,
             'borrower_type': NBB_MAP.get(str(row[ix['NBB']]).strip(), ''),
             'current_monthly_rent': ''}
        if a.synth_fill:
            cid, seg = r['client_id'], r['borrower_type'] or 'OTHER'
            lo, hi = {'FTB': (27, 36), 'BTL': (38, 55)}.get(seg, (34, 50))
            byear = int(r['origination_date'][:4]) - int(lo + h(cid, 'age') * (hi - lo))
            r['date_of_birth'] = f"{byear:04d}-{1 + int(h(cid,'m')*12):02d}-{1 + int(h(cid,'d')*28):02d}"
            i = rate / 12.0
            pay = amount * (i / (1 - (1 + i) ** -months)) if i > 0 else amount / months
            r['gross_monthly_income'] = round(min(12000, max(2200, pay / 0.32)), 0)
            r['gender'] = 'Male' if h(cid, 'g') < 0.5 else 'Female'
            civ = h(cid, 'p') < 0.20
            r['profession'] = 'CIVIL SERVANT' if civ else 'EMPLOYEE PRIVATE SECTOR'
            r['income_type'] = 'CivilServant' if civ else 'EmployeeSalary'
            if r['mortgage_own_funds']:
                r['mortgage_own_funds'] = round(min(float(r['mortgage_own_funds']), 0.25 * amount), 2)
            r['dependants'] = int(h(cid, 'k') * 3)
            inc = float(r['gross_monthly_income'])
            r['primary_current_bal'] = round(inc * (0.3 + h(cid, 'c')), 0)
            r['primary_savings_bal'] = round(inc * (2 + 8 * h(cid, 's')), 0)
            r['primary_invest_bal'] = round(inc * 4 * h(cid, 'i'), 0) if h(cid, 'iv') < 0.4 else 0
            r['els_savings_bal'] = 0; r['els_invest_bal'] = 0
        out.append(r)

    with open(a.out, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
    if a.slice20:
        quota, sl = {'FTB': 14, 'OTHER': 4, 'BTL': 2}, []
        for r in out:
            s = r['borrower_type'] if r['borrower_type'] in quota else 'OTHER'
            if quota.get(s, 0) > 0: sl.append(r); quota[s] -= 1
            if len(sl) == 20: break
        with open(a.slice20, 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(sl)
    print(f"mapped {len(out)} rows -> {a.out} | dropped: {dropped or 'none'}", file=sys.stderr)

if __name__ == '__main__':
    main()
