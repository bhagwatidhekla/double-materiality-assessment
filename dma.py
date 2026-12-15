"""Double materiality assessment (DMA) engine.

Applies ESRS 1 chapter 3 as revised by Commission Delegated Regulation (EU)
2026/1563 to an impacts, risks and opportunities (IRO) register, then rolls
results up to sub-topics and ESRS topics.

Worked example: Atul Ltd, FY2025-26, from public sources only.

Run:  python dma.py
"""
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / 'data'
OUT = HERE / 'outputs'

# Thresholds. Each one is a judgement, explained in METHODOLOGY.md and
# in the Rules sheet of the Excel model.
BASE_RULES = {
    'actual_neg_min': 3.0,   # actual negative impact: severity at or above this
    'pot_neg_high': 4.0,     # potential negative impact: severity this high is material at any likelihood
    'pot_neg_min': 3.0,      # ... or severity at or above this
    'pot_neg_lik': 3,        # ... with likelihood at or above this
    'hr_lik': 2,             # human rights: severity takes precedence, so a lower likelihood bar
    'pos_min': 3.0,          # positive impact: scale and scope average at or above this
    'pos_lik': 3,            # potential positive impact: likelihood at or above this
    'fin_top': 5,            # financial: band 5 is material at any likelihood
    'fin_high': 4, 'fin_high_lik': 2,
    'fin_min': 3, 'fin_min_lik': 3,
}
BANDS = [10, 30, 100, 300]   # Rs cr upper limits of bands 1 to 4

SCENARIOS = {
    'Strict': {'actual_neg_min': 3.5, 'pot_neg_high': 4.5, 'pot_neg_min': 3.5, 'pot_neg_lik': 4,
               'hr_lik': 3, 'pos_min': 3.5, 'pos_lik': 4, 'fin_high_lik': 3, 'fin_min_lik': 4},
    'Base': {},
    'Lenient': {'actual_neg_min': 2.5, 'pot_neg_high': 3.5, 'pot_neg_min': 2.5, 'pot_neg_lik': 2,
                'hr_lik': 1, 'pos_min': 2.5, 'pos_lik': 2, 'fin_high_lik': 1, 'fin_min_lik': 2},
}

TOPICS = {
    'E1': 'Climate change', 'E2': 'Pollution', 'E3': 'Water and marine resources',
    'E4': 'Biodiversity and ecosystems', 'E5': 'Resource use and circular economy',
    'S1': 'Own workforce', 'S2': 'Workers in the value chain', 'S3': 'Affected communities',
    'S4': 'Consumers and end-users', 'G1': 'Business conduct',
}


def load():
    return {
        'topics': pd.read_csv(DATA / 'topic_longlist.csv'),
        'iros': pd.read_csv(DATA / 'iro_register.csv'),
        'brsr': pd.read_csv(DATA / 'atul_brsr_material_issues.csv'),
        'facts': pd.read_csv(DATA / 'company_facts.csv'),
    }


def band(value_cr):
    if pd.isna(value_cr):
        return None
    for i, lim in enumerate(BANDS, start=1):
        if value_cr < lim:
            return i
    return 5


def assess_iro(r, rules):
    """Return (severity, impact_material, fin_band, fin_material) for one IRO row."""
    sev = imp = fb = fin = None
    if r['kind'] == 'Impact':
        if r['sign'] == 'Positive':
            sev = (r['scale'] + r['scope']) / 2
            if r['status'] == 'Actual':
                imp = sev >= rules['pos_min']
            else:
                imp = sev >= rules['pos_min'] and r['likelihood'] >= rules['pos_lik']
        else:
            sev = (r['scale'] + r['scope'] + r['irremediable']) / 3
            if r['status'] == 'Actual':
                imp = sev >= rules['actual_neg_min']
            else:
                lik_bar = rules['hr_lik'] if r['human_rights'] == 'Y' else rules['pot_neg_lik']
                imp = sev >= rules['pot_neg_high'] or (sev >= rules['pot_neg_min'] and r['likelihood'] >= lik_bar)
    else:
        fb = band(r['fin_value_cr'])
        L = r['fin_likelihood']
        fin = (fb >= rules['fin_top']
               or (fb >= rules['fin_high'] and L >= rules['fin_high_lik'])
               or (fb >= rules['fin_min'] and L >= rules['fin_min_lik']))
    return sev, imp, fb, fin


def assess(d, overrides=None):
    rules = dict(BASE_RULES, **(overrides or {}))
    iros = d['iros'].copy()
    res = iros.apply(lambda r: pd.Series(assess_iro(r, rules),
                                         index=['severity', 'impact_material', 'fin_band', 'fin_material']), axis=1)
    iros = pd.concat([iros, res], axis=1)
    iros['material'] = iros['impact_material'].fillna(False).astype(bool) | iros['fin_material'].fillna(False).astype(bool)
    # Scores used only to place points on charts. 3.0 is the line: a material
    # item scores 3 or more, an item that fails its test is capped at 2.75.
    CAP = 2.75
    def imp_score(r):
        if r['kind'] != 'Impact':
            return float('nan')
        return r['severity'] if r['impact_material'] else min(r['severity'], CAP)
    def fin_score(r):
        if r['kind'] == 'Impact':
            return float('nan')
        s = (r['fin_band'] + r['fin_likelihood']) / 2
        return s if r['fin_material'] else min(s, CAP)
    iros['impact_score'] = iros.apply(imp_score, axis=1).astype(float).round(2)
    iros['fin_score'] = iros.apply(fin_score, axis=1).astype(float).round(2)

    t = d['topics'].copy()
    g = iros.groupby('sub_id')
    t['iro_count'] = t['sub_id'].map(g.size()).fillna(0).astype(int)
    t['impact_material'] = t['sub_id'].map(g['impact_material'].apply(lambda s: bool(s.fillna(False).any()))).fillna(False)
    t['fin_material'] = t['sub_id'].map(g['fin_material'].apply(lambda s: bool(s.fillna(False).any()))).fillna(False)
    evident = t['top_down'] == 'Evidently material'
    t['impact_material'] = t['impact_material'] | evident
    t['material'] = t['impact_material'] | t['fin_material']
    t['impact_score'] = t['sub_id'].map(g['impact_score'].max()).fillna(0)
    t['fin_score'] = t['sub_id'].map(g['fin_score'].max()).fillna(0)

    def label(r):
        if r['impact_material'] and r['fin_material']:
            return 'Both'
        if r['impact_material']:
            return 'Impact only'
        if r['fin_material']:
            return 'Financial only'
        return 'Not material'
    t['result'] = t.apply(label, axis=1)

    top = t.groupby('esrs').agg(
        sub_topics=('sub_id', 'size'),
        material_sub_topics=('material', 'sum'),
        impact_material=('impact_material', 'any'),
        fin_material=('fin_material', 'any'),
        impact_score=('impact_score', 'max'),
        fin_score=('fin_score', 'max'),
    ).reindex(list(TOPICS)).reset_index()
    top['topic'] = top['esrs'].map(TOPICS)
    top['material'] = top['impact_material'] | top['fin_material']
    top['result'] = top.apply(label, axis=1)
    top['material_sub_topics'] = top['material_sub_topics'].astype(int)
    return iros, t, top


def compare_brsr(d, top):
    """Compare the DMA result with the material issues in Atul's BRSR (Section A)."""
    b = d['brsr']
    brsr_topics = set()
    for v in b['esrs_topic']:
        brsr_topics.update(x for x in str(v).split(';') if x in TOPICS)
    rows = []
    for _, r in top.iterrows():
        in_b = r['esrs'] in brsr_topics
        in_d = bool(r['material'])
        status = ('In both' if in_b and in_d else 'DMA only' if in_d else 'BRSR only' if in_b else 'Neither')
        rows.append({'esrs': r['esrs'], 'topic': r['topic'], 'dma_result': r['result'],
                     'in_atul_brsr_list': 'Yes' if in_b else 'No', 'comparison': status})
    cmp = pd.DataFrame(rows)
    unmapped = b[b['esrs_topic'].isna() | (b['esrs_topic'].astype(str) == 'None')][['brsr_no', 'brsr_issue', 'mapping_note']]
    return cmp, unmapped


def scenarios(d):
    rows = []
    for name, ov in SCENARIOS.items():
        iros, t, top = assess(d, ov)
        rows.append({'scenario': name,
                     'material_iros': int(iros['material'].sum()),
                     'material_sub_topics': int(t['material'].sum()),
                     'material_topics': int(top['material'].sum()),
                     'material_topic_list': ', '.join(top.loc[top['material'], 'esrs'])})
    return pd.DataFrame(rows)


def headline(iros, t, top, cmp):
    imp = iros[iros['kind'] == 'Impact']
    fin = iros[iros['kind'] != 'Impact']
    return {
        'sub_topics': len(t),
        'top_down_evident_material': int((t['top_down'] == 'Evidently material').sum()),
        'top_down_evident_not': int((t['top_down'] == 'Evidently not material').sum()),
        'top_down_assess': int((t['top_down'] == 'Assess at IRO level').sum()),
        'iros': len(iros), 'impacts': len(imp), 'risks': int((iros['kind'] == 'Risk').sum()),
        'opportunities': int((iros['kind'] == 'Opportunity').sum()),
        'material_impacts': int(imp['impact_material'].sum()),
        'material_fin': int(fin['fin_material'].sum()),
        'material_sub_topics': int(t['material'].sum()),
        'material_topics': int(top['material'].sum()),
        'topics_both': int((top['result'] == 'Both').sum()),
        'dma_only': ', '.join(cmp.loc[cmp['comparison'] == 'DMA only', 'esrs']),
        'brsr_only': ', '.join(cmp.loc[cmp['comparison'] == 'BRSR only', 'esrs']),
        'not_material': ', '.join(top.loc[~top['material'], 'esrs']),
    }


def run(write=True):
    d = load()
    iros, t, top = assess(d)
    cmp, unmapped = compare_brsr(d, top)
    sc = scenarios(d)
    h = headline(iros, t, top, cmp)
    if write:
        OUT.mkdir(exist_ok=True)
        iros.to_csv(OUT / 'iro_results.csv', index=False)
        t.to_csv(OUT / 'subtopic_results.csv', index=False)
        top.to_csv(OUT / 'topic_results.csv', index=False)
        cmp.to_csv(OUT / 'brsr_comparison.csv', index=False)
        sc.to_csv(OUT / 'scenarios.csv', index=False)
    return {'iros': iros, 'subtopics': t, 'topics': top, 'compare': cmp,
            'unmapped': unmapped, 'scenarios': sc, 'headline': h}


if __name__ == '__main__':
    r = run()
    for k, v in r['headline'].items():
        print(f'{k}: {v}')
    print(r['topics'][['esrs', 'topic', 'result', 'material_sub_topics', 'sub_topics']].to_string(index=False))
    print(r['scenarios'].to_string(index=False))
