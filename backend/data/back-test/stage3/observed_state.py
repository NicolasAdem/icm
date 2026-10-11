"""Stage 3 observed After opening state, in personal EUR throughout.

This is the B2 boundary for the finite path, not the legacy Input pipeline.
It never calls Acquired, infers wealth or simulates a recurring month-zero flow.
Source totals and explicit shares are consumed once; immutable personal products
cannot be fed back through the canonical totals interface. B3/B4 consume these
states and contractual terms; B5 supplies the period revenue ledger.
"""
from dataclasses import dataclass, replace
from decimal import Decimal
from datetime import date

from .origin import OriginationContext
from .validate import (CONTRACT_DIR, fail, load_json, validate_assumptions,
                       validate_features, validate_node)


def decimal(value):
    return Decimal(str(value))


@dataclass(frozen=True)
class ObservedProduct:
    product_id: str
    product_type: str
    institution_id: str
    lender_ownership: str
    holding_status: str
    client_share: Decimal
    opening_balance_eur: Decimal
    balance_eur: Decimal
    annual_rate_decimal: Decimal
    ftp_key: str
    fee_schedule_id: str | None
    scheduled_payment_eur: Decimal | None = None
    term_months: int | None = None
    annual_rate_convention: str | None = None
    payment_timing: str | None = None
    first_payment_date: str | None = None
    contract_end_date: str | None = None

    def lender_revenue(self, personal_contribution_eur):
        """Perimeter gate for an already-personal component, including reversals.

        Does not allocate again, calculate accruals or change household cash.
        Verified absence cannot earn even a flat fee. Held zero balances can.
        """
        if self.lender_ownership == 'external' or self.holding_status == 'verified_absent':
            return Decimal(0)
        return personal_contribution_eur


@dataclass(frozen=True)
class FundingDebit:
    product_id: str
    amount_eur: Decimal


@dataclass(frozen=True)
class ObservedState:
    client_id: str
    relationship_id: str
    group_id: str
    origination_date: str
    loan_id: str
    loan_principal_eur: Decimal
    own_funds_eur: Decimal
    products: tuple[ObservedProduct, ...]
    funding_debits: tuple[FundingDebit, ...]
    context: OriginationContext

    def diagnostics(self, config):
        """Optional allocation diagnostics, not validated capital or ranking inputs.

        Bank fractions/source are mandatory when requested; no legacy fallback.
        """
        keys = {'capital_fraction', 'proportional_cost_fraction', 'source_reference'}
        if not isinstance(config, dict) or set(config) != keys:
            fail('C_CONFIG', '$.diagnostics', 'explicit fractions and source required')
        source = config['source_reference']
        if not isinstance(source, str) or not source.strip():
            fail('C_CONFIG', '$.diagnostics.source_reference', 'source required')
        for field in ('capital_fraction', 'proportional_cost_fraction'):
            value = config[field]
            if type(value) not in (int, float) or not decimal(value).is_finite() or not 0 <= value <= 1:
                fail('C_CONFIG', '$.diagnostics.' + field, 'finite fraction required')
        return {'capital_eur': self.loan_principal_eur * decimal(config['capital_fraction']),
                'proportional_cost_eur': self.loan_principal_eur * decimal(config['proportional_cost_fraction'])}


def _account(account):
    balance = decimal(account['balance_total_eur']) * decimal(account['client_share'])
    return ObservedProduct(
        account['account_id'], account['product_type'], account['institution_id'],
        account['lender_ownership'], account['holding_status'], decimal(account['client_share']),
        balance, balance, decimal(account['annual_rate_decimal']), account['ftp_key'],
        account['fee_schedule_id'], contract_end_date=account['contract_end_date'])


def _debt(contract, bank_id, *, index_loan=False):
    share = decimal(contract['client_share'])
    balance = -decimal(contract['original_principal_eur'] if index_loan else
                       contract['opening_principal_total_eur']) * share
    return ObservedProduct(
        contract['loan_id'] if index_loan else contract['obligation_id'],
        'mortgage' if index_loan else 'existing_debt',
        bank_id if index_loan else contract['institution_id'],
        'lender' if index_loan else contract['lender_ownership'], 'held', share,
        balance, balance,
        decimal(contract['accepted_annual_rate'] if index_loan else contract['annual_rate_decimal']),
        contract['ftp_key'], contract['fee_schedule_id'] if index_loan else None,
        decimal(contract['scheduled_payment_total_eur']) * share,
        contract['original_term_months'] if index_loan else contract['remaining_term_months'],
        contract['annual_rate_convention'], contract['payment_timing'], contract['first_payment_date'])


def _prepare_record(record, bank_id, funding_order, path):
    accounts = [_account(a) for a in record['opening_balances']]
    required = decimal(record['own_funds_total_eur']) * decimal(record['own_funds_share'])
    available = sum((max(Decimal(0), p.balance_eur) for p in accounts
                     if p.holding_status == 'held'), Decimal(0))
    if available < required:
        fail('E_OWN_FUNDS_INSUFFICIENT', path + '.own_funds_total_eur',
             'observed personal assets cannot fund the personal contribution; no top-up')
    # Stable, explicit legacy-style drain policy: institution, product type, ID.
    # Mortgage borrower count plays no role in account allocation or priority.
    first_owner = 'lender' if funding_order == 'lender_first' else 'external'
    kind_order = {'current': 0, 'savings': 1, 'investment': 2}
    order = sorted(range(len(accounts)), key=lambda i: (
        accounts[i].lender_ownership != first_owner, kind_order[accounts[i].product_type],
        accounts[i].institution_id, accounts[i].product_id))
    remaining, debits = required, []
    for i in order:
        p = accounts[i]
        used = min(max(Decimal(0), p.balance_eur), remaining)
        if used:
            accounts[i] = replace(p, balance_eur=p.balance_eur - used)
            debits.append(FundingDebit(p.product_id, used))
            remaining -= used
    debts = [_debt(d, bank_id) for d in record['existing_obligations']]
    mortgage = _debt(record['loan'], bank_id, index_loan=True)
    return ObservedState(record['client_id'], record['relationship_id'], record['group_id'],
                         record['origination_date'], record['loan']['loan_id'],
                         -mortgage.balance_eur, required, tuple(accounts + debts + [mortgage]),
                         tuple(debits), OriginationContext(date.fromisoformat(record['origination_date']),
                                                          date.fromisoformat(record['date_of_birth'])))


def prepare_observed_states(features, assumptions, *, funding_order='lender_first'):
    """Validate complete canonical documents and return personal After states.

    Fails atomically; never mutates records, retains a survivor subset, reads
    outcomes or silently supplies missing income/balances/funding/configuration.
    Calling again on the source is deterministic, not a second withdrawal.
    """
    if not isinstance(features, dict):
        fail('C_STATE', '$', 'canonical totals document required, not personal states')
    if funding_order not in ('lender_first', 'external_first'):
        fail('C_CONFIG', '$.funding_order', 'explicit supported drainage order required')
    validate_node(assumptions, load_json(CONTRACT_DIR / 'assumptions_schema.json'), config=True)
    validate_assumptions(assumptions)
    validate_node(features, load_json(CONTRACT_DIR / 'feature_schema.json'))
    validate_features(features, assumptions)
    return tuple(_prepare_record(r, assumptions['bank_id'], funding_order, f'$.records[{i}]')
                 for i, r in enumerate(features['records']))


def load_observed_states(features_path, assumptions_path, *, funding_order='lender_first'):
    return prepare_observed_states(load_json(features_path), load_json(assumptions_path),
                                   funding_order=funding_order)
