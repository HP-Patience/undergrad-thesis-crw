"""Tables 4-17/18: conditional error rates and paired outcomes, no text annotation inputs."""
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.stats import chi2_contingency, norm
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.proportion import proportion_confint

ROOT = Path(__file__).resolve().parents[2]
MODELS = ('chinese-roberta-wwm-ext_s42', 'Qwen3-8B_lora_r16_s42')


def compute():
    tables, hashes = [], {}
    for model in MODELS:
        p = ROOT / 'outputs/predictions' / (model + '.csv')
        hashes[p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
        with p.open(encoding='utf-8-sig', newline='') as f:
            tables.append(list(csv.DictReader(f)))
    # Axes: observed sentiment, RoBERTa correct, Qwen3 correct.
    paired = np.zeros((3, 2, 2), dtype=int)
    cm = np.zeros((3, 3), dtype=int)
    for a, b in zip(*tables, strict=True):
        if (a['text'], a['label']) != (b['text'], b['label']):
            raise ValueError('Test texts or labels do not align')
        label = int(a['label'])
        paired[label, int(a['pred'] == a['label']), int(b['pred'] == b['label'])] += 1
        cm[label, int(b['pred'])] += 1
    assert cm.sum() == 1713 and len({a['text'] for a in tables[0]}) == 1713
    tab = paired.sum(axis=1)
    sizes = tab.sum(1)
    errors = tab[:, 0]
    chi, p, df, expected = chi2_contingency(tab, correction=False)
    lo, hi = proportion_confint(errors, sizes, method='wilson')
    resid = (errors - expected[:, 0]) / np.sqrt(expected[:, 0] * (1 - sizes/cm.sum()) * (1 - errors.sum()/cm.sum()))
    holm = multipletests(2 * norm.sf(abs(resid)), method='holm')[1]
    rows = []
    for i, name in enumerate(['消极', '中性', '积极']):
        both_wrong, q_only, r_only, both_right = paired[i].ravel().tolist()
        rows.append(dict(label=name, n=int(sizes[i]), errors=int(errors[i]), rate=float(errors[i]/sizes[i]),
                         wilson95=[float(lo[i]),float(hi[i])], residual=float(resid[i]), p_holm=float(holm[i]),
                         both_right=both_right, qwen_only=q_only, roberta_only=r_only, both_wrong=both_wrong,
                         net_gain=q_only-r_only))
    return dict(seed=42, input_sha256=hashes, qwen_confusion=cm.tolist(), rows=rows,
                chi2=float(chi), df=int(df), p=float(p), expected_min=float(expected.min()),
                V=float(np.sqrt(chi/cm.sum())))


if __name__ == '__main__':
    result = compute()
    out = ROOT / 'outputs/analysis/extension/paired_errors.json'
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8', newline='\n')
    print('Net correct by label:', [r['net_gain'] for r in result['rows']], 'Chi-square:', result['chi2'])
