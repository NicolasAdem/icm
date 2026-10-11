"""Origin-only decisions, including all applicable reasons and reconciled counts.

Unknown fields and broken configuration are run errors. Excluded rows remain in
the private decision ledger and identity graph; they never depend on outcomes.
"""
from collections import defaultdict
import copy
from datetime import date
from decimal import Decimal as D

from .validate import (CONTRACT_DIR, ContractError, fail, load_json, validate_node,
    validate_assumptions, validate_features, validate_allocations, validate_households)
from .household_path import build_household_paths, validate_path_config
from .contract_accrual import validate_config, _check_contracts
from .grouping import prepare_cohort, canonical


def rules():
    return load_json(CONTRACT_DIR/'eligibility.json')['rules']


def _reason(error):
    code = str(error).split(' ', 1)[0]
    if not code.startswith('E_'):
        raise error
    return code


def _schema_errors(value, schema, path='$'):
    """Visit every supplied leaf without fixing, imputing or coercing it."""
    errors = set()
    if schema['type'] == 'object' and isinstance(value, dict):
        if set(value)-set(schema['properties']):
            fail('C_UNKNOWN', path, 'undeclared origin fields')
        errors.update(['E_REQUIRED'] if set(schema['required'])-set(value) else [])
        for key, child in schema['properties'].items():
            if key in value:
                errors.update(_schema_errors(value[key], child, path+'.'+key))
        return errors
    if schema['type'] == 'array' and isinstance(value, list):
        if len(value)<schema.get('minItems',0) or len(value)>schema.get('maxItems',10**18):
            errors.add(schema.get('x-error-code','E_VALUE'))
        if schema.get('uniqueItems') and len({canonical(v) for v in value}) != len(value):
            errors.add(schema.get('x-error-code','E_VALUE'))
        for index, child in enumerate(value):
            errors.update(_schema_errors(child,schema['items'],f'{path}[{index}]'))
        return errors
    try:
        validate_node(value, schema, path)
    except ContractError as error:
        errors.add(_reason(error))
    return errors


def _structural_schema(schema):
    """Types/dates/required fields without eligibility enums or numeric bounds."""
    result={k:v for k,v in schema.items() if k not in ('enum','const','minimum','maximum','exclusiveMinimum')}
    if 'properties' in result: result['properties']={k:_structural_schema(v) for k,v in result['properties'].items()}
    if 'items' in result: result['items']=_structural_schema(result['items'])
    return result


def _partial_reasons(r,assumptions):
    """Assess independent supplied fields even when another required field is absent.

    A predicate whose own inputs are missing remains unassessable; E_REQUIRED
    already records the missing fields. No replacement values are constructed.
    """
    found=set()
    def check(code,predicate):
        try:
            if predicate(): found.add(code)
        except (KeyError,TypeError,ValueError,AttributeError):
            pass  # The schema collector separately counts the absent/invalid input.
    def origin(): return date.fromisoformat(r['origination_date'])
    def age():
        birth=date.fromisoformat(r['date_of_birth']); o=origin()
        return o.year-birth.year-((o.month,o.day)<(birth.month,birth.day))
    check('E_VINTAGE',lambda:origin().year not in (2016,2017,2018,2019))
    check('E_AGE',lambda:not 25<=age()<=59)
    check('E_PROFESSION',lambda:r['income']['profession_id'] not in {p['id'] for p in assumptions['profession_mapping']})
    for field in ('source','income','household'):
        key='as_of_date' if field=='source' else 'source_date'
        check('E_ORIGIN_SOURCE',lambda:date.fromisoformat(r[field][key])>origin())
    check('E_OWN_FUNDS_INSUFFICIENT',lambda:sum(max(D(0),D(str(a['balance_total_eur']))*D(str(a['client_share'])))
        for a in r['opening_balances'] if a['holding_status']=='held' and a['product_type'] in ('current','savings','investment'))
        <D(str(r['own_funds_total_eur']))*D(str(r['own_funds_share'])))
    for collection in ('opening_balances','existing_obligations'):
        if not isinstance(r,dict) or not isinstance(r.get(collection),list): continue
        for item in r[collection]:
            check('E_ORIGIN_SOURCE',lambda:date.fromisoformat(item['source_date'])>origin())
            check('E_TERM_DEPOSIT',lambda:item['product_type']=='term_deposit')
            check('E_OBLIGATION_TYPE',lambda:item['product_type']=='current' and item['lender_ownership']=='external' and item['balance_total_eur']<0)
    try: validate_households([r])
    except ContractError as error: found.add(_reason(error))
    except (KeyError,TypeError,ValueError): pass
    return found


def _semantic_reasons(r, assumptions):
    """Independent origin predicates; called only on schema-complete records."""
    found=set()
    origin,birth=date.fromisoformat(r['origination_date']),date.fromisoformat(r['date_of_birth'])
    if origin.year not in (2016,2017,2018,2019): found.add('E_VINTAGE')
    age=origin.year-birth.year-((origin.month,origin.day)<(birth.month,birth.day))
    if not 25<=age<=59: found.add('E_AGE')
    if r['income']['profession_id'] not in {p['id'] for p in assumptions['profession_mapping']}:
        found.add('E_PROFESSION')
    sources=[r['source']['as_of_date'],r['income']['source_date'],r['household']['source_date']]
    sources += [a['source_date'] for a in r['opening_balances']+r['existing_obligations']]
    if any(date.fromisoformat(s)>origin for s in sources): found.add('E_ORIGIN_SOURCE')
    for a in r['opening_balances']:
        if a['product_type']=='term_deposit': found.add('E_TERM_DEPOSIT')
        if a['product_type']=='current' and a['lender_ownership']=='external' and a['balance_total_eur']<0:
            found.add('E_OBLIGATION_TYPE')
        if (len(a['holder_ids'])!=a['holder_count'] or r['client_id'] not in a['holder_ids']
                or (a['institution_id']==assumptions['bank_id'])!=(a['lender_ownership']=='lender')):
            found.add('E_LINKS')
        if (a['holding_status']=='verified_absent' and a['balance_total_eur']!=0
                or a['product_type']!='current' and a['balance_total_eur']<0
                or a['contract_end_date'] and date.fromisoformat(a['contract_end_date'])<=origin):
            found.add('E_OPENINGS')
    for loan in [r['loan'],*r['existing_obligations']]:
        if len(loan['borrower_ids'])!=loan['borrower_count'] or r['client_id'] not in loan['borrower_ids']:
            found.add('E_LINKS')
        if date.fromisoformat(loan['first_payment_date'])<=origin: found.add('E_VALUE')
    available=sum(max(D(0),D(str(a['balance_total_eur']))*D(str(a['client_share'])))
        for a in r['opening_balances'] if a['holding_status']=='held' and a['product_type'] in ('current','savings','investment'))
    if available<D(str(r['own_funds_total_eur']))*D(str(r['own_funds_share'])):
        found.add('E_OWN_FUNDS_INSUFFICIENT')
    try:
        validate_households([r])
    except ContractError as error:
        found.add(_reason(error))
    return found


def summarize(decisions):
    codes=[r['code'] for r in rules()]
    def empty():
        return dict(supplied=0,eligible=0,excluded=0,duplicates=0,
                    primary_reasons=dict.fromkeys(codes,0),all_reasons=dict.fromkeys(codes,0))
    total=empty(); strata={}
    for row in decisions:
        key=(row['vintage'],row['sole_joint'])
        part=strata.setdefault(key,dict(vintage=key[0],sole_joint=key[1],**empty()))
        for counts in (total,part):
            counts['supplied']+=1
            counts['duplicates' if row['duplicate'] else 'excluded' if row['reasons'] else 'eligible']+=1
            if row['reasons']:
                counts['primary_reasons'][row['reasons'][0]]+=1
                for code in row['reasons']: counts['all_reasons'][code]+=1
    return dict(total,strata=[strata[k] for k in sorted(strata)])


def classify(features, assumptions, curves, accrual, funding_order):
    validate_node(assumptions,load_json(CONTRACT_DIR/'assumptions_schema.json'),config=True)
    validate_assumptions(assumptions); validate_path_config(curves,assumptions); validate_config(accrual)
    if funding_order not in ('lender_first','external_first'):
        fail('C_CONFIG','$','explicit funding policy required')
    schema=load_json(CONTRACT_DIR/'feature_schema.json')
    # Validate the envelope separately; individual scope failures are countable.
    envelope=copy.deepcopy(schema); envelope['properties']['records']={'type':'array','items':{'type':'object','required':[],'properties':{}},'minItems':1}
    wrapper=dict(features,records=[{}])
    validate_node(wrapper,envelope)
    if not isinstance(features['records'],list) or not features['records']:
        fail('C_COHORT','$','nonempty supplied origin inventory required')
    if features['data_kind']!=assumptions['data_kind']: fail('C_CONFIG','$','provenance mismatch')
    record_schema=schema['properties']['records']['items']
    order=[r['code'] for r in rules()]
    reasons=[]; shape_valid=[]
    for r in features['records']:
        errors=_schema_errors(r,record_schema)
        errors.update(_partial_reasons(r,assumptions))
        # Semantic checks require typed fields; no temporary default records.
        if not _schema_errors(r,_structural_schema(record_schema)):
            shape_valid.append(r)
            errors.update(_semantic_reasons(r,assumptions))
            try:
                validate_features(dict(features,records=[r]),assumptions)
            except ContractError as error: errors.add(_reason(error))
            if not errors:
                try:
                    paths=build_household_paths(dict(features,records=[r]),assumptions,curves,funding_order=funding_order)
                    _check_contracts(paths[0])  # Origin contracts only; never forecast-based selection.
                except ContractError as error: errors.add(_reason(error))
        reasons.append(errors)
    # Cross-person origin conflicts are assigned to all members of the affected
    # origin component. Exact source copies do not create false share conflicts.
    buckets=defaultdict(list)
    for i,r in enumerate(features['records']):
        if r not in shape_valid: continue
        buckets[('household',r['household_id'],r['origination_date'])].append(i)
        for entity in [('loan',r['loan']['loan_id'])]+[('account',a['account_id']) for a in r['opening_balances']]:
            buckets[(*entity,r['origination_date'])].append(i)
    for key,indices in buckets.items():
        unique={canonical(features['records'][i]):features['records'][i] for i in indices}
        if len(unique)<2: continue
        try:
            (validate_households if key[0]=='household' else validate_allocations)(list(unique.values()))
        except ContractError as error:
            for i in indices: reasons[i].add(_reason(error))
    decisions=[]; accepted=[]
    for i,(r,errors) in enumerate(zip(features['records'],reasons)):
        if errors-set(order): fail('C_COHORT','$','unregistered origin reason')
        origin=r.get('origination_date','') if isinstance(r,dict) else ''
        n=r.get('loan',{}).get('borrower_count') if isinstance(r,dict) and isinstance(r.get('loan'),dict) else None
        decisions.append(dict(row=i,origin_sha256=__import__('hashlib').sha256(canonical(r).encode()).hexdigest(),
            vintage=origin[:4] if isinstance(origin,str) and origin[:4].isdigit() else 'unknown',
            sole_joint='sole' if n==1 else 'joint' if type(n)==int and n>1 else 'unknown',
            reasons=[code for code in order if code in errors],duplicate=False))
        if not errors: accepted.append(copy.deepcopy(r))
    return dict(features=dict(features,records=accepted),decisions=decisions,flow=summarize(decisions))


def prepare(features, assumptions, curves, accrual, funding_order, links, protocol):
    result=classify(features,assumptions,curves,accrual,funding_order)
    cohort=prepare_cohort(result['features'],assumptions,links,protocol)
    chosen={(r['relationship_id'],r['origination_date'],r['loan']['loan_id']) for r in cohort['features']['records']}
    seen=set()
    for decision,r in zip(result['decisions'],features['records']):
        if decision['reasons']: continue
        key=(r['relationship_id'],r['origination_date'],r['loan']['loan_id'])
        if key in seen: decision['duplicate']=True
        elif key not in chosen: decision['reasons']=['E_LATER_INDEX']
        seen.add(key)
    result.update(cohort=cohort,flow=summarize(result['decisions']))
    return result
