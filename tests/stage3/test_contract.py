"""B1 release contract regressions. All records here are fabricated."""
import copy
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
FIX = ROOT / "tests/fixtures/stage3"
CONTRACT = ROOT / "config/stage3"
VALIDATOR = ROOT / "backend/data/back-test/stage3/validate.py"


@pytest.fixture
def validator():
    assert VALIDATOR.is_file(), "B1 requires a strict Stage 3 validator; legacy intake defaults are unsafe"
    spec = importlib.util.spec_from_file_location("stage3_contract", VALIDATOR)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read(name):
    return json.loads((FIX / name).read_text(encoding="utf-8"))


def check(validator, tmp_path, kind, data):
    path = tmp_path / "synthetic.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return validator.validate_file(path, kind, assumptions_path=FIX / "assumptions.synthetic.json")


def change(data, path, value):
    target = data
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value


def test_sole_and_joint_with_separate_account_holders(validator, tmp_path):
    data = read("features.valid.json")
    before = copy.deepcopy(data)
    result = check(validator, tmp_path, "features", data)
    assert result == before  # validation must not default, allocate or mutate
    joint = result["records"][1]
    assert joint["loan"]["borrower_count"] == 2
    assert joint["opening_balances"][0]["holder_count"] == 1
    assert joint["opening_balances"][1]["holder_count"] == 2


def test_lender_investment_has_fees_but_no_deposit_ftp(validator, tmp_path):
    data = read("features.valid.json")
    asset = data["records"][0]["opening_balances"][0]
    asset["product_type"] = "investment"
    asset["ftp_key"] = "not_applicable"
    assert check(validator, tmp_path, "features", data) == data
    asset["ftp_key"] = "deposit"
    with pytest.raises(validator.ContractError, match="C_CONFIG"):
        check(validator, tmp_path, "features", data)


@pytest.mark.parametrize("collection", ["opening_balances", "existing_obligations"])
def test_institution_agrees_with_lender_ownership(validator, tmp_path, collection):
    data = read("features.valid.json")
    item = data["records"][0][collection][0]
    item["institution_id"] = "SYN-EXTERNAL" if item["lender_ownership"] == "lender" else "SYN-BANK"
    with pytest.raises(validator.ContractError, match="E_LINKS"):
        check(validator, tmp_path, "features", data)


@pytest.mark.parametrize("path,value,code", [
    (("horizon_months",), 36, "C_HORIZON"),
    (("records", 1, "horizon_months"), 36, "C_HORIZON"),
    (("records", 1, "country"), "NL", "E_COUNTRY"),
    (("records", 1, "currency"), "USD", "E_CURRENCY"),
    (("records", 0, "loan", "accepted_annual_rate"), "3.5%", "E_VALUE"),
    (("records", 0, "loan", "accepted_annual_rate"), "3,50", "E_VALUE"),
    (("records", 0, "loan", "accepted_annual_rate"), 3.5, "E_VALUE"),
    (("records", 0, "loan", "original_term_months"), 240.5, "E_VALUE"),
    (("records", 0, "dependants_today"), "3+", "E_VALUE"),
    (("records", 0, "dependants_today"), True, "E_VALUE"),
    (("records", 0, "dependants_today"), 1.5, "E_VALUE"),
    (("records", 0, "income", "regular_net_eur"), None, "E_VALUE"),
    (("records", 0, "income", "type"), "gross_salary", "E_INCOME"),
    (("records", 0, "income", "pay_basis"), "13.92", "E_PAY_BASIS"),
    (("records", 0, "income", "profession_id"), "UNMATCHED", "E_PROFESSION"),
    (("records", 0, "income", "source_date"), "2020-01-01", "E_ORIGIN_SOURCE"),
    (("records", 0, "date_of_birth"), "2010-01-01", "E_AGE"),
    (("records", 0, "origination_date"), "2021-01-01", "E_VINTAGE"),
    (("records", 0, "origination_date"), "2016-02-30", "E_VALUE"),
    (("records", 0, "planned_retirement_within_60_months"), True, "E_RETIREMENT"),
    (("records", 0, "opening_balances_complete"), False, "E_OPENINGS"),
    (("records", 0, "existing_obligations_complete"), False, "E_OBLIGATIONS"),
    (("records", 0, "loan", "rate_type"), "variable", "E_RATE_TYPE"),
    (("records", 0, "loan", "repayment_type"), "interest_only", "E_REPAYMENT"),
    (("records", 0, "loan", "purpose"), "refinance", "E_PURPOSE"),
    (("records", 0, "loan", "occupancy"), "buy_to_let", "E_OCCUPANCY"),
    (("records", 0, "loan", "borrower_count"), 2, "E_LINKS"),
    (("records", 0, "loan", "client_share"), 0, "E_VALUE"),
    (("records", 1, "household", "expenditure_share"), "50%", "E_VALUE"),
    (("records", 0, "opening_balances", 0, "holding_status"), "unknown", "E_OPENINGS"),
    (("records", 0, "opening_balances", 0, "holder_count"), 2, "E_LINKS"),
    (("records", 0, "opening_balances", 0, "holding_status"), "verified_absent", "E_OPENINGS"),
    (("records", 0, "existing_obligations", 0, "rate_type"), "revolving", "E_OBLIGATION_TYPE"),
    (("records", 0, "existing_obligations", 0, "source_date"), "2020-01-01", "E_ORIGIN_SOURCE"),
])
def test_rejects_unsupported_origin_values(validator, tmp_path, path, value, code):
    data = read("features.valid.json")
    change(data, path, value)
    with pytest.raises(validator.ContractError, match=code):
        check(validator, tmp_path, "features", data)


@pytest.mark.parametrize("field", ["client_id", "group_id", "income", "household", "own_funds_total_eur", "own_funds_share", "opening_balances", "existing_obligations", "source"])
def test_required_origin_fields_never_default(validator, tmp_path, field):
    data = read("features.valid.json")
    del data["records"][0][field]
    with pytest.raises(validator.ContractError, match="E_REQUIRED"):
        check(validator, tmp_path, "features", data)


@pytest.mark.parametrize("field", ["actual_default_date", "future_income", "realised_revenue_60m", "extra_unknown"])
def test_feature_outcome_boundary(validator, tmp_path, field):
    data = read("features.valid.json")
    data["records"][0][field] = "sensitive-value-not-for-errors"
    with pytest.raises(validator.ContractError, match="C_UNKNOWN") as error:
        check(validator, tmp_path, "features", data)
    assert "sensitive-value-not-for-errors" not in str(error.value)


@pytest.mark.parametrize("literal", ["NaN", "Infinity", "-Infinity", "1e999"])
def test_nonfinite_json_rejected_by_shared_parser(validator, tmp_path, literal):
    path = tmp_path / "nonfinite.json"
    path.write_text('{"x":' + literal + '}', encoding="utf-8")
    with pytest.raises(validator.ContractError, match="C_NUMBER"):
        validator.load_json(path)


def test_duplicate_json_keys_rejected(validator, tmp_path):
    path = tmp_path / "duplicate.json"
    path.write_text('{"country":"BE","country":"NL"}', encoding="utf-8")
    with pytest.raises(validator.ContractError, match="C_DUPLICATE_KEY"):
        validator.load_json(path)


def test_negative_revenue_and_month60_reversal_are_valid(validator, tmp_path):
    data = read("outcomes.valid.json")
    data["records"][0]["months"][0]["mortgage_net_interest_after_ftp_eur"] = -50.0
    data["records"][0]["months"][59]["net_fees_commissions_eur"] = -25.0
    assert check(validator, tmp_path, "outcomes", data) == data


@pytest.mark.parametrize("defect,code", [("missing_month", "C_COVERAGE"), ("duplicate_month", "C_COVERAGE"), ("month0", "E_VALUE"), ("principal", "C_UNKNOWN"), ("missing_component", "E_REQUIRED"), ("unknown_coverage", "C_COVERAGE"), ("early_extract", "C_COVERAGE"), ("closure_without_evidence", "C_COVERAGE"), ("duplicate_id", "C_DUPLICATE_ID")])
def test_outcome_contract_fails_whole_file(validator, tmp_path, defect, code):
    data = read("outcomes.valid.json")
    record = data["records"][0]
    if defect == "missing_month":
        record["months"].pop()
    elif defect == "duplicate_month":
        record["months"][1]["month"] = 1
    elif defect == "month0":
        record["months"][0]["month"] = 0
    elif defect == "principal":
        record["months"][0]["principal_repayment_eur"] = 100
    elif defect == "missing_component":
        del record["months"][0]["deposit_margin_eur"]
    elif defect == "unknown_coverage":
        record["months"][0]["coverage"] = "missing"
    elif defect == "early_extract":
        data["extraction_date"] = "2017-01-01"
    elif defect == "closure_without_evidence":
        record["months"][0]["coverage"] = "documented_closure_zero"
    elif defect == "duplicate_id":
        data["records"].append(copy.deepcopy(record))
    with pytest.raises(validator.ContractError, match=code):
        check(validator, tmp_path, "outcomes", data)


def test_required_bank_slots_fail_when_empty(validator):
    for kind in ("assumptions", "bank_mapping"):
        with pytest.raises(validator.ContractError, match="C_CONFIG"):
            validator.validate_file(CONTRACT / (kind + ".json"), kind)


@pytest.mark.parametrize("slot", ["ftp_mapping", "fee_schedule", "profession_mapping", "net_income_scenario", "cost_of_living", "product_policy", "overdraft_terms", "allocation_policy"])
@pytest.mark.parametrize("empty", [None, "", [], {}])
def test_no_empty_configuration_slot(validator, tmp_path, slot, empty):
    data = read("assumptions.synthetic.json")
    data[slot] = empty
    with pytest.raises(validator.ContractError, match="C_CONFIG"):
        check(validator, tmp_path, "assumptions", data)


def test_synthetic_assumptions_cannot_validate_empirical_features(validator, tmp_path):
    data = read("features.valid.json")
    data["data_kind"] = "EMPIRICAL"
    with pytest.raises(validator.ContractError, match="C_CONFIG"):
        check(validator, tmp_path, "features", data)


@pytest.mark.parametrize("filename,code", [("features.mixed_horizon.json", "C_HORIZON"), ("features.non_be.json", "E_COUNTRY"), ("features.non_eur.json", "E_CURRENCY"), ("features.percent.json", "E_VALUE"), ("features.missing_income.json", "E_REQUIRED"), ("features.dependants_bracket.json", "E_VALUE")])
def test_shipped_failure_examples(validator, filename, code):
    with pytest.raises(validator.ContractError, match=code):
        validator.validate_file(FIX / filename, "features", assumptions_path=FIX / "assumptions.synthetic.json")


def test_cli_exit_codes_and_no_record_echo():
    assert VALIDATOR.is_file(), "B1 validator CLI is missing"
    base = [sys.executable, str(VALIDATOR), "--schema", "features", "--assumptions", str(FIX / "assumptions.synthetic.json"), "--file"]
    good = subprocess.run(base + [str(FIX / "features.valid.json")], capture_output=True, text=True)
    bad = subprocess.run(base + [str(FIX / "features.percent.json")], capture_output=True, text=True)
    assert good.returncode == 0, good.stderr
    assert bad.returncode == 2
    assert "E_VALUE" in bad.stderr
    assert "SYN-P1" not in good.stdout + bad.stderr


def test_origin_only_exclusions_and_field_documentation():
    assert (CONTRACT / "eligibility.json").is_file(), "B1 origin-only exclusion register missing"
    rules = json.loads((CONTRACT / "eligibility.json").read_text())["rules"]
    assert len({r["code"] for r in rules}) == len(rules)
    for rule in rules:
        assert rule["origin_fields"] and rule["decision_time"] == "origination"
        assert not any("outcome" in path or "coverage" in path for path in rule["origin_fields"])
    def walk(schema):
        assert "default" not in schema
        if schema["type"] == "object":
            assert set(schema["required"]) == set(schema["properties"])
            assert schema["additionalProperties"] is False
            for field in schema["properties"].values():
                walk(field)
        elif schema["type"] == "array":
            walk(schema["items"])
        else:
            assert schema.get("description") and schema.get("x-unit") and schema.get("x-source")
    walk(json.loads((CONTRACT / "feature_schema.json").read_text()))


def test_report_requires_every_gate(validator, tmp_path):
    data = read("report.synthetic.json")
    assert check(validator, tmp_path, "report", data) == data
    expected = {"complete_manifest", "fixed_candidate_parameters", "independent_sealed_outcomes", "origin_features", "finite_score_ledger", "complete_observation", "joins_and_group_split", "one_fit", "valid_metrics", "complete_report"}
    assert set(data["gates"]) == expected
    for gate in expected:
        bad = copy.deepcopy(data)
        del bad["gates"][gate]
        with pytest.raises(validator.ContractError, match="E_REQUIRED"):
            check(validator, tmp_path, "report", bad)


def test_protocol_freezes_the_accepted_experiment():
    path = CONTRACT / "protocol.json"
    assert path.is_file(), "B1 completed protocol is missing"
    protocol = json.loads(path.read_text())
    assert protocol["horizon_months"] == 60
    assert protocol["split"]["calibration_fraction"] == 0.5
    assert protocol["split"]["vintage_order"] == [2016, 2017, 2018, 2019]
    assert protocol["fit"]["minimum_slope"] == 0
    assert protocol["bootstrap"]["draws"] == 10000
    assert protocol["bootstrap"]["seed"] == 20261010
    assert protocol["outcome_missingness_policy"] == "halt_whole_primary_study"
    pointer = (ROOT / "config/FREEZE_MANIFEST.md").read_text(encoding="utf-8")
    assert "stage3/PROTOCOL.md" in pointer and "superseded" in pointer.lower()
