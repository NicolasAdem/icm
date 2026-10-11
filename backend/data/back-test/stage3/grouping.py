"""Origin-only index selection and the fixed B1 connected-group split."""
import copy
from datetime import date
import hashlib
import json

from .validate import CONTRACT_DIR, fail, load_json, validate_features, validate_node

VINTAGES = (2016, 2017, 2018, 2019)
SALT = 'ICM-STAGE3-BE60-20261010-v1'


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def check_protocol(protocol):
    reference = load_json(CONTRACT_DIR / 'protocol.json')
    if (protocol != reference or protocol['split']['salt'] != SALT
            or protocol['split']['calibration_fraction'] != .5
            or protocol['split']['vintage_order'] != list(VINTAGES)
            or protocol['fit']['minimum_slope'] != 0 or protocol['fit']['icm_fits'] != 1):
        fail('C_PROTOCOL', '$.protocol', 'only the frozen Stage 3 experiment is supported')


def split_groups(groups, protocol):
    check_protocol(protocol)
    if (not groups or len({g['group_id'] for g in groups}) != len(groups)
            or any(g['vintage'] not in VINTAGES for g in groups)):
        fail('C_GROUP', '$.groups', 'distinct groups in the frozen vintage window required')
    assignments, odd_calibration = {}, True
    for vintage in VINTAGES:
        ordered = sorted((g['group_id'] for g in groups if g['vintage'] == vintage),
            key=lambda gid: (hashlib.sha256((SALT + ':' + gid).encode('utf-8')).hexdigest(), gid))
        half = len(ordered) // 2
        assignments.update((gid, 'calibration') for gid in ordered[:half])
        assignments.update((gid, 'holdout') for gid in ordered[half:2*half])
        if len(ordered) % 2:
            assignments[ordered[-1]] = 'calibration' if odd_calibration else 'holdout'
            odd_calibration = not odd_calibration
    return assignments


def _origin_links(record):
    entities = [('relationship', record['relationship_id'], [record['client_id']]),
                ('loan', record['loan']['loan_id'], record['loan']['borrower_ids'])]
    entities += [('account', a['account_id'], a['holder_ids'])
                 for a in record['opening_balances'] if a['holding_status'] == 'held']
    entities += [('loan', a['obligation_id'], a['borrower_ids'])
                 for a in record['existing_obligations']]
    return {(kind, entity, person, record['origination_date'])
            for kind, entity, people in entities for person in people}


def prepare_cohort(features, assumptions, links, protocol):
    """Input candidates have already passed origin eligibility (B8 counts it).

    Validate each complete candidate before selection, retain all identity links
    including excluded people, collapse identical copies and select one earliest
    eligible origination per canonical personal relationship. Same-day ties use
    loan ID, never row order or outcomes. Aliased personal relationships fail;
    the bank must supply one stable relationship ID per person.
    """
    check_protocol(protocol)
    validate_node(features, load_json(CONTRACT_DIR / 'feature_schema.json'))
    validate_node(links, load_json(CONTRACT_DIR / 'links_schema.json'))
    if links['data_kind'] != features['data_kind']:
        fail('C_GROUP', '$.links', 'identity and feature provenance must agree')
    parent = {}

    def find(node):
        parent.setdefault(node, node)
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    def join(left, right):
        left, right = find(left), find(right)
        if left != right:
            parent[max(left, right)] = min(left, right)

    available = set()
    for link in links['records']:
        if date.fromisoformat(link['as_of_date']) > date.fromisoformat(link['origin_date']):
            fail('E_ORIGIN_SOURCE', '$.links', 'identity evidence postdates its origination')
        if date.fromisoformat(link['origin_date']).year not in VINTAGES:
            fail('E_VINTAGE', '$.links', 'identity links must belong to the frozen origin window')
        node = (link['kind'], link['entity_id'])
        join(node, ('person', link['client_id']))
        available.add((link['kind'], link['entity_id'], link['client_id'], link['origin_date']))

    unique, people, relationships = {}, {}, {}
    for record in features['records']:
        candidate = dict(features, records=[record])
        validate_features(candidate, assumptions)
        rid, pid = record['relationship_id'], record['client_id']
        if (people.setdefault(pid, rid) != rid or relationships.setdefault(rid, pid) != pid):
            fail('C_IDENTITY', '$.records', 'one stable personal relationship per client required')
        if not _origin_links(record) <= available:
            fail('C_GROUP', '$.links', 'origin relationship, loan and held-account links must be complete')
        key = (rid, record['origination_date'], record['loan']['loan_id'])
        # Supplied group labels are never trusted or part of origin equality.
        clean = copy.deepcopy(record)
        clean['group_id'] = 'computed-after-identity-linkage'
        if key in unique and unique[key] != clean:
            fail('C_DUPLICATE_ID', '$.records', 'conflicting copies of an origination')
        unique[key] = clean
    selected = {}
    for key, record in sorted(unique.items()):
        selected.setdefault(key[0], record)
    if not selected:
        fail('C_GROUP', '$.records', 'nonempty eligible index cohort required')
    components = {}
    for node in sorted(parent):
        components.setdefault(find(node), []).append(node)
    group_ids = {root: 'g-' + hashlib.sha256(canonical(nodes).encode('utf-8')).hexdigest()
                 for root, nodes in components.items()}
    grouped = {}
    for record in selected.values():
        root = find(('person', record['client_id']))
        gid = group_ids[root]
        record['group_id'] = gid
        grouped.setdefault(gid, dict(group_id=gid, members=components[root], index_relationships=[],
                                    vintage=9999))
        group = grouped[gid]
        group['index_relationships'].append(record['relationship_id'])
        group['vintage'] = min(group['vintage'], int(record['origination_date'][:4]))
    groups = [grouped[gid] for gid in sorted(grouped)]
    allocation = split_groups(groups, protocol)
    cohort = dict(features, records=list(selected.values()))
    validate_features(cohort, assumptions)
    assignments = [dict(relationship_id=r['relationship_id'], client_id=r['client_id'],
        group_id=r['group_id'], origination_date=r['origination_date'],
        vintage=grouped[r['group_id']]['vintage'], split=allocation[r['group_id']])
        for r in cohort['records']]
    return dict(features=cohort, groups=groups, assignments=assignments,
        index_counts=dict(input_rows=len(features['records']), duplicates=len(features['records'])-len(unique),
                          later_originations=len(unique)-len(selected), index_rows=len(selected)))
