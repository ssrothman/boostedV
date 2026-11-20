"""Efficiencies, fake rates and resolutions of the dilepton selection variants (ZX_careful step 2) from the NANO written by
simulation/configs/leptonStudy_cfg.py. Design and definitions: ZX_careful_step2_plan.md.

    python3 leptonStudy.py --variants ../simulation/configs/ZX_careful_step2.yaml --sample NAME FILE [FILE ...] [--csv out.csv]

Per sample and variant (all weighted by Generator_weight):
  den        events with a generator Z -> ll of the variant's flavour inside the acceptance (dressed leptons)
  true       events whose selected pair is that Z's two leptons (matched final-state pTs, opposite members)
  wrong      pair of genuine prompt leptons of the right flavour that is not the Z pair (or the event has no such Z)  [class (a)]
  notLepton  at least one selected lepton is not a genuine prompt lepton of the right flavour (jet, other flavour, non-prompt, tau) [class (b)]
eff = true / den; the fake rates are wrong / sumw and notLepton / sumw, with sumw the sum of the generator weights of all
processed events (Runs tree), so they are rates per event of the sample.
"""
import argparse
import csv

import awkward as ak
import numpy as np
import uproot
import yaml

# genClass values of the candidate tables
CLASS_Z, CLASS_PROMPT = 1, 2
RTOL = 1e-2   # relative tolerance when matching a selected lepton's genPt to the Z lepton's pt (packed gen pt precision)


def isClose(a, b, rtol=RTOL):
    return abs(a - b) <= rtol * abs(b)


def pairCategory(classLead, classSub, genPtLead, genPtSub, zFound, zPostM, zPostP):
    """0 true Z pair, 1 wrong leptons or no Z (class a), 2 not genuine prompt leptons (class b); element-wise."""
    bothZ = (classLead == CLASS_Z) & (classSub == CLASS_Z)
    straight = isClose(genPtLead, zPostM) & isClose(genPtSub, zPostP)
    crossed = isClose(genPtLead, zPostP) & isClose(genPtSub, zPostM)
    true = zFound & bothZ & (straight | crossed)
    genuine = (classLead >= CLASS_Z) & (classLead <= CLASS_PROMPT) & (classSub >= CLASS_Z) & (classSub <= CLASS_PROMPT)
    return ak.where(true, 0, ak.where(genuine, 1, 2))


def inAcceptance(genz, flavour, ptMin, absEtaMax):
    """Events with a generator Z -> ll of `flavour` (11 or 13) whose dressed leptons pass the cuts; ptMin = (lead, sub)."""
    pts = [genz['dressm_pt'], genz['dressp_pt']]
    etas = [genz['dressm_eta'], genz['dressp_eta']]
    lead, sub = np.maximum(*pts), np.minimum(*pts)
    ok = (lead >= ptMin[0]) & (sub >= ptMin[1]) & (abs(etas[0]) < absEtaMax) & (abs(etas[1]) < absEtaMax)
    return genz['found'] & (genz['flavour'] == flavour) & ok


def pairRows(events, flavour):
    """The pair rows of the variants of `flavour` (0 muon, 1 electron) with the category of each, as an awkward record array
    (event axis kept): variant, category and the pair's pt, eta, phi, mass."""
    var = events['Var']
    cand = events['Mu'] if flavour == 0 else events['El']
    rows = var[var['flavour'] == flavour]
    lead, sub = cand[rows['lead']], cand[rows['sub']]
    genz = events['GenZ']
    cat = pairCategory(lead['genClass'], sub['genClass'], lead['genPt'], sub['genPt'], genz['found'],
                       genz['postm_pt'], genz['postp_pt'])
    return ak.with_field(rows, cat, 'category')


def summarize(events, sumw, variantNames, accept, flavourOfVariant):
    """One dict per variant: weighted den, true, wrong, notLepton (with sums of squares, suffix 2) and the rates."""
    w = events['weight']
    out = []
    for flavour, label in ((0, 13), (1, 11)):
        rows = pairRows(events, flavour)
        den = accept[label]
        for v, name in enumerate(variantNames):
            if flavourOfVariant[v] != flavour:
                continue
            mine = rows[rows['variant'] == v]
            has = ak.num(mine) > 0
            cat = ak.fill_none(ak.firsts(mine['category']), -1)
            rec = {'variant': name, 'flavour': label}
            for key, mask in (('den', den), ('true', den & (cat == 0)), ('wrong', has & (cat == 1)), ('notLepton', has & (cat == 2))):
                x = w[mask]
                rec[key], rec[key + '2'] = float(ak.sum(x)), float(ak.sum(x * x))
            d = rec['den']
            rec['eff'] = rec['true'] / d if d else float('nan')
            rec['effErr'] = np.sqrt(max(rec['eff'] * (1 - rec['eff']), 0) * rec['den2']) / d if d else float('nan')
            for key in ('wrong', 'notLepton'):
                rec[key + 'Rate'] = rec[key] / sumw
                rec[key + 'RateErr'] = np.sqrt(rec[key + '2']) / sumw
            out.append(rec)
    return out


def robustWidth(x):
    """Median and half the 16-84% interval of x."""
    x = np.asarray(x)
    if len(x) == 0:
        return float('nan'), float('nan')
    lo, med, hi = np.quantile(x, [0.1587, 0.5, 0.8413])
    return float(med), float((hi - lo) / 2)


def dressedPair(genz):
    """pt, mass of the dressed gen lepton pair (massless leptons)."""
    p1, p2 = genz['dressm_pt'], genz['dressp_pt']
    e1, e2, f1, f2 = genz['dressm_eta'], genz['dressp_eta'], genz['dressm_phi'], genz['dressp_phi']
    px, py = p1 * np.cos(f1) + p2 * np.cos(f2), p1 * np.sin(f1) + p2 * np.sin(f2)
    m2 = 2 * p1 * p2 * (np.cosh(e1 - e2) - np.cos(f1 - f2))
    return np.hypot(px, py), np.sqrt(np.maximum(m2, 0))


def resolution(events, variantNames, flavourOfVariant):
    """Per variant, for true pairs: (reco - gen) / gen of the pair pt and mass against the dressed gen pair; median and robust width."""
    genPt, genMass = dressedPair(events['GenZ'])
    out = []
    for flavour in (0, 1):
        rows = pairRows(events, flavour)
        for v, name in enumerate(variantNames):
            if flavourOfVariant[v] != flavour:
                continue
            mine = rows[(rows['variant'] == v) & (rows['category'] == 0)]
            has = ak.num(mine) > 0
            r = ak.firsts(mine[has])
            dpt = (r['pt'] - genPt[has]) / genPt[has]
            dm = (r['mass'] - genMass[has]) / genMass[has]
            rec = {'variant': name, 'n': int(ak.sum(has))}
            rec['ptMedian'], rec['ptWidth'] = robustWidth(ak.to_numpy(dpt))
            rec['massMedian'], rec['massWidth'] = robustWidth(ak.to_numpy(dm))
            out.append(rec)
    return out


def zipTable(tree, prefix):
    """The columns <prefix>_<field> of a NANO tree as an array of records (event axis kept)."""
    names = [k for k in tree.keys() if k.startswith(prefix + '_')]
    arrays = tree.arrays(names, library='ak')
    return ak.zip({k[len(prefix) + 1:]: arrays[k] for k in names})


def load(files):
    """(events record array, sum of generator weights of all processed events) of NANO files from leptonStudy_cfg.py."""
    chunks, sumw = [], 0.0
    for f in files:
        with uproot.open(f) as root:
            t = root['Events']
            sumw += float(np.sum(root['Runs']['genEventSumw'].array(library='np')))
            chunks.append(ak.zip({'weight': t['Generator_weight'].array(library='ak'), 'GenZ': zipTable(t, 'GenZ'),
                                  'Var': zipTable(t, 'LepStudyVar'), 'Mu': zipTable(t, 'LepStudyMu'),
                                  'El': zipTable(t, 'LepStudyEl')}, depth_limit=1))
    return ak.concatenate(chunks), sumw


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--variants', required=True, help='ZX_careful_step2.yaml')
    ap.add_argument('--sample', required=True)
    ap.add_argument('files', nargs='+')
    ap.add_argument('--csv')
    args = ap.parse_args()
    variants = yaml.safe_load(open(args.variants))['variants']
    names = [v['name'] for v in variants]
    flav = [0 if v['name'].startswith('mu_') else 1 for v in variants]
    events, sumw = load(args.files)
    accept = {13: inAcceptance(events['GenZ'], 13, (5, 5), 2.5), 11: inAcceptance(events['GenZ'], 11, (5, 5), 2.5)}
    rows = summarize(events, sumw, names, accept, flav)
    for r in rows:
        r['sample'] = args.sample
        print('%-28s eff %.3f +- %.3f  wrong %.2e  notLepton %.2e  (den %.3g)' % (
            r['variant'], r['eff'], r['effErr'], r['wrongRate'], r['notLeptonRate'], r['den']))
    if args.csv:
        with open(args.csv, 'w', newline='') as f:
            wr = csv.DictWriter(f, fieldnames=list(rows[0]))
            wr.writeheader()
            wr.writerows(rows)


if __name__ == '__main__':
    main()
