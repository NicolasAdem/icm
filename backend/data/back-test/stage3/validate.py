"""Strict, dependency-free Stage 3 contract reader. No scoring or imputation.

All document kinds use the same JSON decoder and schema walker. Only the
closed JSON Schema vocabulary used in config/stage3 is supported here.
Errors contain reason codes and structural paths, never supplied values.
"""
from __future__ import annotations

import argparse
import calendar
from datetime import date
from decimal import Decimal
import json
import math
from pathlib import Path
import re
import sys

CONTRACT_DIR = Path(__file__).resolve().parents[4] / "config" / "stage3"
SCHEMAS = {"features": "feature_schema.json", "outcomes": "outcome_schema.json",
           "assumptions": "assumptions_schema.json", "bank_mapping": "bank_mapping_schema.json",
           "report": "report_schema.json"}
COMPONENTS = ("mortgage_net_interest_after_ftp_eur", "other_lending_net_interest_after_ftp_eur",
              "deposit_margin_eur", "net_fees_commissions_eur")


class ContractError(ValueError):
    """A hard contract failure; callers must not continue with partial records."""


def fail(code, path, message):
    raise ContractError(f"{code} at {path}: {message}")


def load_json(path):
    """No duplicate keys, nonfinite numbers, coercion or permissive CSV parsing."""
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                fail("C_DUPLICATE_KEY", "$", "duplicate JSON member")
            result[key] = value
        return result

    def finite_float(token):
        value = float(token)
        if not math.isfinite(value):
            fail("C_NUMBER", "$", "nonfinite number")
        return value

    def invalid_constant(_):
        fail("C_NUMBER", "$", "nonfinite number")

    try:
        with Path(path).open(encoding="utf-8") as handle:
            return json.load(handle, object_pairs_hook=pairs, parse_float=finite_float,
                             parse_constant=invalid_constant)
    except (OSError, UnicodeError):
        fail("C_IO", "$", "cannot read UTF-8 contract file")
    except (json.JSONDecodeError, RecursionError):
        fail("C_JSON", "$", "invalid JSON document")


def validate_node(value, schema, path="$", config=False):
    """Validate the release's schema subset without converting any input."""
    code = "C_CONFIG" if config else schema.get("x-error-code", "E_VALUE")
    kinds = schema["type"]
    kinds = kinds if isinstance(kinds, list) else [kinds]
    actual = ("null" if value is None else "boolean" if type(value) is bool
              else "integer" if type(value) is int else "number" if type(value) is float
              else "string" if type(value) is str else "array" if type(value) is list
              else "object" if type(value) is dict else "invalid")
    if actual not in kinds and not (actual == "integer" and "number" in kinds):
        fail(code, path, "wrong type; no coercion or missing-value substitution")
    if "const" in schema and (value != schema["const"] or type(value) is not type(schema["const"])):
        fail(code, path, "required constant differs")
    if "enum" in schema and value not in schema["enum"]:
        fail(code, path, "unsupported value")
    if value is None:
        return
    if actual == "object":
        for key in schema["required"]:
            if key not in value:
                fail("C_CONFIG" if config else "E_REQUIRED", path + "." + key, "required field absent")
        if set(value) - set(schema["properties"]):
            fail("C_CONFIG" if config else "C_UNKNOWN", path, "undeclared fields are forbidden")
        for key, child in schema["properties"].items():
            validate_node(value[key], child, path + "." + key, config)
    elif actual == "array":
        if len(value) < schema.get("minItems", 0) or len(value) > schema.get("maxItems", sys.maxsize):
            fail(code, path, "invalid number of entries")
        if schema.get("uniqueItems") and len({json.dumps(v, sort_keys=True) for v in value}) != len(value):
            fail(code, path, "entries must be unique")
        for i, item in enumerate(value):
            validate_node(item, schema["items"], f"{path}[{i}]", config)
    elif actual == "string":
        if len(value) < schema.get("minLength", 0) or not value.strip() or value != value.strip():
            fail(code, path, "blank or padded text is forbidden")
        if "pattern" in schema and re.fullmatch(schema["pattern"], value) is None:
            fail(code, path, "invalid format")
        if schema.get("format") == "date":
            try:
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
                    raise ValueError
                date.fromisoformat(value)
            except ValueError:
                fail(code, path, "expected a real ISO date")
    elif actual in ("integer", "number"):
        if actual == "number" and not math.isfinite(value):
            fail("C_NUMBER", path, "nonfinite number")
        if ("minimum" in schema and value < schema["minimum"]
                or "exclusiveMinimum" in schema and value <= schema["exclusiveMinimum"]
                or "maximum" in schema and value > schema["maximum"]):
            fail(code, path, "number outside contract bounds")


def unique(records, key, path, code="C_DUPLICATE_ID"):
    values = [record[key] for record in records]
    if len(set(values)) != len(values):
        fail(code, path, "duplicate identifier")


def anniversary(origin, months):
    index = origin.year * 12 + origin.month - 1 + months
    year, month0 = divmod(index, 12)
    month = month0 + 1
    return date(year, month, min(origin.day, calendar.monthrange(year, month)[1]))


def validate_owner(item, bank_id, path):
    if (item["institution_id"] == bank_id) != (item["lender_ownership"] == "lender"):
        fail("E_LINKS", path, "institution and lender ownership disagree")


def validate_allocations(records):
    """Reconcile repeated origin snapshots without requiring excluded co-owners.

    Explicit shares are authoritative, not reciprocal holder/borrower counts.
    All represented owners must agree on the source total and contract. A full
    set sums to one; a subset may not over-allocate or fabricate absent people.
    Account snapshots at different origins are distinct observations.
    """
    groups = {}
    def add(key, client, owners, share, terms):
        group = groups.setdefault(key, {'owners': set(owners), 'terms': terms, 'shares': {}})
        if group['owners'] != set(owners) or group['terms'] != terms or client in group['shares']:
            fail('E_SHARES', '$.records', 'conflicting ownership totals or contract snapshots')
        group['shares'][client] = Decimal(str(share))

    for r in records:
        client, origin, loan = r['client_id'], r['origination_date'], r['loan']
        add(('loan', loan['loan_id'], origin), client, loan['borrower_ids'], loan['client_share'],
            {k: v for k, v in loan.items() if k not in ('client_share', 'borrower_ids')})
        add(('own_funds', loan['loan_id'], origin), client, loan['borrower_ids'], r['own_funds_share'],
            r['own_funds_total_eur'])
        for collection, id_key, owners_key in (
                ('opening_balances', 'account_id', 'holder_ids'),
                ('existing_obligations', 'obligation_id', 'borrower_ids')):
            for item in r[collection]:
                add((collection, item['institution_id'], item[id_key], origin), client,
                    item[owners_key], item['client_share'],
                    {k: v for k, v in item.items() if k not in ('client_share', owners_key)})
    present_at_origin = {}
    for record in records:
        present_at_origin.setdefault(record['origination_date'], set()).add(record['client_id'])
    for key, group in groups.items():
        if key[0] in ('opening_balances', 'existing_obligations'):
            required = group['owners'] & present_at_origin[key[-1]]
            if not required.issubset(group['shares']):
                fail('E_SHARES', '$.records', 'represented co-owner omitted an observed shared holding')
        total = sum(group['shares'].values())
        complete = set(group['shares']) == group['owners']
        if total > 1 or (complete and total != 1):
            fail('E_SHARES', '$.records', 'personal shares must reconcile to the observed total')


def validate_features(data, assumptions):
    if data["data_kind"] != assumptions["data_kind"]:
        fail("C_CONFIG", "$.data_kind", "feature and assumption provenance must match")
    professions = {item["id"] for item in assumptions["profession_mapping"]}
    ftp = {item["key"]: item["role"] for item in assumptions["ftp_mapping"]}
    fees = {item["id"] for item in assumptions["fee_schedule"]}
    unique(data["records"], "relationship_id", "$.records")
    unique(data["records"], "client_id", "$.records")
    # B5 carried guard: no availability/locked-principal contract exists yet.
    # Count affected origin records (not accounts) before B2 tries to drain them.
    term_deposit_count = sum(any(a['product_type'] == 'term_deposit'
        for a in r['opening_balances']) for r in data['records'])
    if term_deposit_count:
        error = ContractError('E_TERM_DEPOSIT at $.records.opening_balances: '
                              'unsupported term deposits at origination')
        error.exclusion_counts = {'E_TERM_DEPOSIT': term_deposit_count}
        raise error
    for i, r in enumerate(data["records"]):
        path = f"$.records[{i}]"
        origin = date.fromisoformat(r["origination_date"])
        birth = date.fromisoformat(r["date_of_birth"])
        if origin.year not in (2016, 2017, 2018, 2019):
            fail("E_VINTAGE", path + ".origination_date", "outside frozen index window")
        age = origin.year - birth.year - ((origin.month, origin.day) < (birth.month, birth.day))
        if not 25 <= age <= 59:
            fail("E_AGE", path + ".date_of_birth", "outside restricted working-age cohort")
        if r["income"]["profession_id"] not in professions:
            fail("E_PROFESSION", path + ".income.profession_id", "unmatched frozen profession ID")
        sources = [(r["source"]["as_of_date"], ".source.as_of_date"),
                   (r["income"]["source_date"], ".income.source_date"),
                   (r["household"]["source_date"], ".household.source_date")]
        for collection in ("opening_balances", "existing_obligations"):
            sources.extend((item["source_date"], f".{collection}[{j}].source_date") for j, item in enumerate(r[collection]))
        for source, suffix in sources:
            if date.fromisoformat(source) > origin:
                fail("E_ORIGIN_SOURCE", path + suffix, "evidence postdates origination")
        for j, contract in enumerate([r["loan"], *r["existing_obligations"]]):
            cp = path + (".loan" if j == 0 else f".existing_obligations[{j - 1}]")
            if j:
                validate_owner(contract, assumptions["bank_id"], cp)
            if len(contract["borrower_ids"]) != contract["borrower_count"] or r["client_id"] not in contract["borrower_ids"]:
                fail("E_LINKS", cp, "borrower identity/count mismatch")
            if date.fromisoformat(contract["first_payment_date"]) <= origin:
                fail("E_VALUE", cp + ".first_payment_date", "next scheduled payment must follow origin")
            expected = "household_only" if contract.get("lender_ownership") == "external" else "loan_funding_charge"
            if (expected == "household_only" and contract["ftp_key"] != expected
                    or expected != "household_only" and ftp.get(contract["ftp_key"]) != expected):
                fail("C_CONFIG", cp + ".ftp_key", "missing or incompatible FTP role")
        if r["loan"]["fee_schedule_id"] not in fees:
            fail("C_CONFIG", path + ".loan.fee_schedule_id", "unknown fee schedule")
        unique(r["opening_balances"], "account_id", path + ".opening_balances")
        unique(r["existing_obligations"], "obligation_id", path + ".existing_obligations")
        for j, account in enumerate(r["opening_balances"]):
            ap = f"{path}.opening_balances[{j}]"
            validate_owner(account, assumptions["bank_id"], ap)
            if len(account["holder_ids"]) != account["holder_count"] or r["client_id"] not in account["holder_ids"]:
                fail("E_LINKS", ap, "account-holder identity/count mismatch")
            if (account["holding_status"] == "verified_absent" and account["balance_total_eur"] != 0
                    or account["product_type"] != "current" and account["balance_total_eur"] < 0):
                fail("E_OPENINGS", ap, "balance inconsistent with observed holding/type")
            if account["contract_end_date"] and date.fromisoformat(account["contract_end_date"]) <= origin:
                fail("E_OPENINGS", ap + ".contract_end_date", "opening holding has expired")
            if account["lender_ownership"] == "external":
                valid_ftp = account["ftp_key"] == "household_only"
            elif account["product_type"] == "investment":
                valid_ftp = account["ftp_key"] == "not_applicable"
            else:
                valid_ftp = ftp.get(account["ftp_key"]) == "deposit_deployment_credit"
            if not valid_ftp or account["fee_schedule_id"] not in fees:
                fail("C_CONFIG", ap, "missing or incompatible product FTP/fee mapping")
    validate_allocations(data['records'])
    validate_households(data['records'])


def monthly_net_salary(income):
    """Already-personal net salary: annualise once, never tax or weight again."""
    regular = Decimal(str(income['regular_net_eur']))
    if income['pay_basis'] == 'annual':
        regular /= 12
    return regular + Decimal(str(income['annual_extra_net_eur'])) / 12


def validate_households(records):
    """One consistent observed budget per household/origin, allocated only once.

    Some adults may be outside the cohort. Their expenditure is not reassigned
    to represented clients; only a fully represented household must sum to one.
    """
    groups = {}
    for r in records:
        household = r['household']
        if r['dependants_today'] != household['dependants_today']:
            fail('E_HOUSEHOLD', '$.records', 'origin dependant counts disagree')
        key = (r['household_id'], r['origination_date'])
        terms = {k: v for k, v in household.items() if k != 'expenditure_share'}
        group = groups.setdefault(key, {'terms': terms, 'shares': [], 'income': Decimal(0)})
        if terms != group['terms']:
            fail('E_HOUSEHOLD', '$.records', 'conflicting observed household snapshots')
        group['shares'].append(Decimal(str(household['expenditure_share'])))
        group['income'] += monthly_net_salary(r['income'])
    for group in groups.values():
        n, adults = len(group['shares']), group['terms']['adults']
        share = sum(group['shares'])
        if (n > adults or share > 1 or n == adults and share != 1
                or group['income'] > Decimal(str(group['terms']['net_monthly_income_eur']))):
            fail('E_HOUSEHOLD', '$.records', 'household composition, income or spending shares do not reconcile')


def validate_outcomes(data):
    unique(data["records"], "relationship_id", "$.records")
    extraction = date.fromisoformat(data["extraction_date"])
    for i, record in enumerate(data["records"]):
        path = f"$.records[{i}]"
        origin = date.fromisoformat(record["origination_date"])
        if extraction < anniversary(origin, 60):
            fail("C_COVERAGE", "$.extraction_date", "extract predates full follow-up")
        if sorted(item["month"] for item in record["months"]) != list(range(1, 61)):
            fail("C_COVERAGE", path + ".months", "require each of months 1-60 exactly once")
        for value in record["events"].values():
            if value and not origin <= date.fromisoformat(value) <= extraction:
                fail("C_COVERAGE", path + ".events", "event outside observable date range")
        for j, month in enumerate(record["months"]):
            mp = f"{path}.months[{j}]"
            if date.fromisoformat(month["period_end_date"]) != anniversary(origin, month["month"]):
                fail("C_COVERAGE", mp + ".period_end_date", "period does not match contractual month")
            if month["coverage"] == "documented_closure_zero":
                closure = record["events"]["closure_date"]
                if (not closure or not month["closure_evidence_ref"]
                        or date.fromisoformat(closure) > anniversary(origin, month["month"] - 1)
                        or any(month[key] != 0 for key in COMPONENTS)):
                    fail("C_COVERAGE", mp, "closure zeros require complete prior closure evidence and zero components")


def validate_assumptions(data):
    for name, key in (("ftp_mapping", "key"), ("fee_schedule", "id"), ("profession_mapping", "id")):
        unique(data[name], key, "$." + name, "C_CONFIG")
    ftp = {item["key"]: item["role"] for item in data["ftp_mapping"]}
    if not {"loan_funding_charge", "deposit_deployment_credit"} <= set(ftp.values()):
        fail("C_CONFIG", "$.ftp_mapping", "both funding and deployment roles are required")
    if ftp.get(data["overdraft_terms"]["ftp_key"]) != "loan_funding_charge":
        fail("C_CONFIG", "$.overdraft_terms.ftp_key", "overdraft must use funding-charge role")
    def provenance(node):
        if isinstance(node, dict):
            if data["data_kind"] == "EMPIRICAL" and node.get("status") == "synthetic_only":
                fail("C_CONFIG", "$", "synthetic assumptions cannot be used empirically")
            for child in node.values():
                provenance(child)
        elif isinstance(node, list):
            for child in node:
                provenance(child)
    provenance(data)


def validate_file(path, kind, *, assumptions_path=None):
    """Return the unchanged complete document, or reject the whole file."""
    if kind not in SCHEMAS:
        fail("C_CONFIG", "$", "unknown document kind")
    data = load_json(path)
    validate_node(data, load_json(CONTRACT_DIR / SCHEMAS[kind]), config=kind in ("assumptions", "bank_mapping"))
    if kind == "features":
        if assumptions_path is None:
            fail("C_CONFIG", "$", "explicit assumptions file required; no legacy defaults")
        validate_features(data, validate_file(assumptions_path, "assumptions"))
    elif kind == "outcomes":
        validate_outcomes(data)
    elif kind == "assumptions":
        validate_assumptions(data)
    return data


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schema", required=True, choices=SCHEMAS)
    parser.add_argument("--file", required=True, type=Path)
    parser.add_argument("--assumptions", type=Path)
    args = parser.parse_args(argv)
    try:
        data = validate_file(args.file, args.schema, assumptions_path=args.assumptions)
    except ContractError as error:
        print(str(error), file=sys.stderr)
        return 2
    print(f"CONTRACT ACCEPTED: {args.schema}; {data.get('data_kind', 'configuration')}; not scoring or empirical validation")
    return 0


if __name__ == "__main__":
    sys.exit(main())
