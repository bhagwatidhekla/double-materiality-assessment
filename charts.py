"""Charts for the double materiality assessment. Run: python charts.py"""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import dma

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'outputs')
GREEN, GOLD, BLUE, RUST, GREY, PALE = '#1f6f4a', '#e0a21b', '#5b8fb9', '#b5523b', '#8c8c8c', '#e6e6e6'
RESULT_COL = {'Both': GREEN, 'Impact only': BLUE, 'Financial only': GOLD, 'Not material': GREY}

plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 11, 'axes.titlesize': 13, 'axes.titleweight': 'bold',
    'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': GREY, 'axes.grid': True,
    'grid.color': '#e6e6e6', 'axes.axisbelow': True, 'figure.dpi': 160, 'savefig.bbox': 'tight',
    'legend.frameon': False,
})


def _legend(ax, loc='lower right', keys=None):
    keys = keys or list(RESULT_COL)
    ax.legend(handles=[Patch(color=RESULT_COL[k]) for k in keys], labels=keys, loc=loc, fontsize=9)


def fig_matrix(top):
    """Topic-level double materiality matrix."""
    fig, ax = plt.subplots(figsize=(8.5, 6.2))
    offsets = {}
    for _, r in top.iterrows():
        x, y = r['fin_score'], r['impact_score']
        key = (round(x, 1), round(y, 1))
        n = offsets.get(key, 0); offsets[key] = n + 1
        ax.scatter(x, y, s=260, color=RESULT_COL[r['result']], edgecolor='white', lw=1.5, zorder=3)
        ax.annotate(f"{r['esrs']} {r['topic']}", (x, y), xytext=(12, -4 - 13 * n), textcoords='offset points',
                    fontsize=9.5)
    ax.set_xlim(-0.2, 5.6); ax.set_ylim(-0.2, 5.4)
    ax.axhline(3, color=GREY, lw=1, ls='--'); ax.axvline(3, color=GREY, lw=1, ls='--')
    ax.text(5.55, 3.05, 'threshold', ha='right', va='bottom', fontsize=8.5, color='#555555')
    ax.set_xlabel('Financial score (highest risk or opportunity)')
    ax.set_ylabel('Impact score (highest impact)')
    ax.set_title('Double materiality matrix, Atul Ltd FY2025-26 (public data)')
    _legend(ax, 'lower right')
    fig.text(0.01, -0.02, 'Impact score = severity; financial score = average of magnitude band and likelihood. Items that fail their test are capped at 2.75.',
             fontsize=8.5, color='#555555')
    return fig


def fig_funnel(h):
    """From long list to material topics."""
    steps = [
        ('ESRS sub-topics on the long list', h['sub_topics']),
        ('Concluded top-down (evident either way)', h['top_down_evident_material'] + h['top_down_evident_not']),
        ('IROs assessed bottom-up', h['iros']),
        ('Material IROs', h['material_impacts'] + h['material_fin']),
        ('Material sub-topics', h['material_sub_topics']),
        ('Material ESRS topics (of 10)', h['material_topics']),
    ]
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    labels = [s[0] for s in steps][::-1]; vals = [s[1] for s in steps][::-1]
    cols = [GREEN, GREEN, GREEN, BLUE, BLUE, GREY][::-1]
    ax.barh(labels, vals, color=cols)
    for y, v in enumerate(vals):
        ax.text(v + 0.5, y, str(v), va='center', fontsize=10, fontweight='bold')
    ax.set_xlim(0, max(vals) * 1.15)
    ax.set_xlabel('Count')
    ax.set_title('From long list to material topics')
    ax.grid(axis='y', visible=False)
    return fig


def fig_subtopics(t):
    """Result for every sub-topic, grouped by ESRS topic."""
    t = t.iloc[::-1].reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(9, 8.2))
    for y, r in t.iterrows():
        ax.barh(y, 1, color=RESULT_COL[r['result']])
        mark = {'Evidently material': ' (top-down: material)', 'Evidently not material': ' (top-down: not material)'}.get(r['top_down'], '')
        ax.text(0.02, y, f"{r['sub_id']}  {r['sub_topic']}{mark}", va='center', fontsize=8.8,
                color='white' if r['result'] != 'Not material' else 'black')
    ax.set_xlim(0, 1); ax.set_ylim(-0.6, len(t) - 0.4)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ['left', 'bottom']:
        ax.spines[s].set_visible(False)
    ax.grid(False)
    ax.set_title('Result for each of the 26 sub-topics')
    ax.legend(handles=[Patch(color=RESULT_COL[k]) for k in RESULT_COL], labels=list(RESULT_COL),
              loc='upper center', bbox_to_anchor=(0.5, -0.01), ncol=4, fontsize=9)
    return fig


def fig_compare(cmp):
    """This DMA against the material issues in Atul's BRSR."""
    c = cmp.iloc[::-1].reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    for y, r in c.iterrows():
        ax.scatter(0, y, s=180, color=GREEN if r['in_atul_brsr_list'] == 'Yes' else 'white', edgecolor=GREEN, lw=1.5)
        ax.scatter(1, y, s=180, color=BLUE if r['dma_result'] != 'Not material' else 'white', edgecolor=BLUE, lw=1.5)
        txt = {'In both': 'In both', 'DMA only': 'Only in this DMA', 'BRSR only': 'Only in the BRSR list', 'Neither': 'Neither'}[r['comparison']]
        ax.text(1.25, y, txt, va='center', fontsize=9.5,
                color=RUST if r['comparison'] in ('DMA only', 'BRSR only') else '#333333',
                fontweight='bold' if r['comparison'] in ('DMA only', 'BRSR only') else 'normal')
    ax.set_yticks(range(len(c))); ax.set_yticklabels([f"{e} {t}" for e, t in zip(c['esrs'], c['topic'])])
    ax.set_xticks([0, 1]); ax.set_xticklabels(["Atul's BRSR\nmaterial issues", 'This DMA\n(ESRS)'])
    ax.set_xlim(-0.4, 2.1); ax.grid(False)
    ax.set_title('Material topics: Atul\'s BRSR list against this DMA')
    return fig


def fig_scenarios(sc):
    fig, ax = plt.subplots(figsize=(7.5, 4))
    cols = [GREY, GREEN, GOLD]
    ax.bar(sc['scenario'], sc['material_topics'], color=cols, width=0.55)
    for x, (v, lst) in enumerate(zip(sc['material_topics'], sc['material_topic_list'])):
        ax.text(x, v + 0.2, f'{v} of 10', ha='center', fontweight='bold')
    ax.set_ylim(0, 11.5); ax.set_ylabel('Material ESRS topics')
    ax.set_title('How the result moves with the thresholds')
    ax.grid(axis='x', visible=False)
    return fig


def make_all(res=None):
    res = res or dma.run()
    os.makedirs(OUT, exist_ok=True)
    figs = {
        'fig1_matrix': fig_matrix(res['topics']),
        'fig2_funnel': fig_funnel(res['headline']),
        'fig3_subtopics': fig_subtopics(res['subtopics']),
        'fig4_brsr_compare': fig_compare(res['compare']),
        'fig5_scenarios': fig_scenarios(res['scenarios']),
    }
    paths = []
    for name, fig in figs.items():
        p = os.path.join(OUT, name + '.png')
        fig.savefig(p); plt.close(fig); paths.append(p)
    return paths


if __name__ == '__main__':
    for p in make_all():
        print(p)
