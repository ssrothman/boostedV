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
import json
import os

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
            out.append(withRates(rec, sumw))
    return out


def withRates(rec, sumw):
    """`rec` (the weighted sums) with the efficiency and the fake rates added."""
    d = rec['den']
    rec['eff'] = rec['true'] / d if d else float('nan')
    rec['effErr'] = np.sqrt(max(rec['eff'] * (1 - rec['eff']), 0) * rec['den2']) / d if d else float('nan')
    for key in ('wrong', 'notLepton'):
        rec[key + 'Rate'] = rec[key] / sumw
        rec[key + 'RateErr'] = np.sqrt(rec[key + '2']) / sumw
    return rec


def chunked(files, size):
    """Yield load(...) of consecutive groups of `size` files, to bound the memory."""
    for i in range(0, len(files), size):
        yield load(files[i:i + size])


def triggerCounts(events, mask, combinations, values, edges):
    """Weighted counts behind triggerEfficiency: (den, den2, {name: num}) per bin, which add up over chunks of events."""
    w = ak.to_numpy(events['weight'])[ak.to_numpy(mask)]
    x = ak.to_numpy(values)[ak.to_numpy(mask)]
    den, den2 = np.histogram(x, edges, weights=w)[0], np.histogram(x, edges, weights=w * w)[0]
    num = {}
    for name, paths in combinations.items():
        fired = np.zeros(len(w), dtype=bool)
        for p in paths:
            fired |= ak.to_numpy(events['HLT'][p])[ak.to_numpy(mask)].astype(bool)
        num[name] = np.histogram(x[fired], edges, weights=w[fired])[0]
    return den, den2, num


def triggerEfficiency(events, mask, combinations, values, edges):
    """Efficiency of each trigger combination (name -> list of HLTBits columns, OR-ed) among the events in `mask`, in bins of
    `values` (one number per event) with edges `edges`: {name: (eff, err)} arrays; weighted, binomial error of the weighted sum.
    With negative generator weights (NLO samples) a bin's weighted efficiency can leave [0, 1] and the error is only indicative."""
    return efficiencies(*triggerCounts(events, mask, combinations, values, edges))


def efficiencies(den, den2, num):
    """{name: (eff, err)} from the counts of triggerCounts."""
    out = {}
    for name, n in num.items():
        with np.errstate(divide='ignore', invalid='ignore'):
            eff = np.where(den > 0, n / den, np.nan)
            err = np.sqrt(np.maximum(eff * (1 - eff), 0) * den2) / den
        out[name] = (eff, err)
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


def resolutionValues(events, variantNames, flavourOfVariant):
    """Per variant, for true pairs, (name, (reco - gen) / gen of the pair pt, the same of the mass) against the dressed gen pair."""
    genPt, genMass = dressedPair(events['GenZ'])
    for flavour in (0, 1):
        rows = pairRows(events, flavour)
        for v, name in enumerate(variantNames):
            if flavourOfVariant[v] != flavour:
                continue
            mine = rows[(rows['variant'] == v) & (rows['category'] == 0)]
            has = ak.num(mine) > 0
            r = ak.firsts(mine[has])
            yield name, ak.to_numpy((r['pt'] - genPt[has]) / genPt[has]), ak.to_numpy((r['mass'] - genMass[has]) / genMass[has])


def resolution(events, variantNames, flavourOfVariant):
    """Per variant, for true pairs: (reco - gen) / gen of the pair pt and mass against the dressed gen pair; median and robust width."""
    out = []
    for name, dpt, dm in resolutionValues(events, variantNames, flavourOfVariant):
        rec = {'variant': name, 'n': len(dpt)}
        rec['ptMedian'], rec['ptWidth'] = robustWidth(dpt)
        rec['massMedian'], rec['massWidth'] = robustWidth(dm)
        out.append(rec)
    return out


RES_EDGES = np.linspace(-1.0, 1.0, 2001)


def resolutionHists(events, variantNames, flavourOfVariant):
    """{variant: {'n', 'pt', 'mass'}}: unweighted counts of the relative differences in RES_EDGES (out-of-range values in the end bins);
    they add up over chunks."""
    out = {}
    for name, dpt, dm in resolutionValues(events, variantNames, flavourOfVariant):
        clip = lambda x: np.clip(x, RES_EDGES[0], RES_EDGES[-1] - 1e-9)
        out[name] = {'n': len(dpt), 'pt': np.histogram(clip(dpt), RES_EDGES)[0], 'mass': np.histogram(clip(dm), RES_EDGES)[0]}
    return out


def histQuantiles(counts, edges=RES_EDGES):
    """Median and half the 16-84% interval from histogram counts (linear interpolation inside the bin)."""
    counts = np.asarray(counts, dtype=float)
    if counts.sum() == 0:
        return float('nan'), float('nan')
    cdf = np.concatenate([[0.0], np.cumsum(counts)]) / counts.sum()
    lo, med, hi = np.interp([0.1587, 0.5, 0.8413], cdf, edges)
    return float(med), float((hi - lo) / 2)


def zipTable(tree, prefix):
    """The columns <prefix>_<field> of a NANO tree as an array of records (event axis kept)."""
    names = [k for k in tree.keys() if k.startswith(prefix + '_')]
    arrays = tree.arrays(names, library='ak')
    return ak.zip({k[len(prefix) + 1:]: arrays[k] for k in names})


def load(files, sumw=None):
    """(events record array, sum of generator weights of all processed events) of NANO files from leptonStudy_cfg.py;
    `sumw` replaces the Runs-tree sum (the merged sample.json holds the sum over the jobs used)."""
    chunks, total = [], 0.0
    for f in files:
        kw = {'handler': uproot.source.xrootd.XRootDSource} if f.startswith('root://') else {}
        with uproot.open(f, **kw) as root:
            t = root['Events']
            total += float(np.sum(root['Runs']['genEventSumw'].array(library='np')))
            chunks.append(ak.zip({'weight': t['Generator_weight'].array(library='ak'), 'GenZ': zipTable(t, 'GenZ'),
                                  'HLT': zipTable(t, 'HLTBits'), 'Var': zipTable(t, 'LepStudyVar'), 'Mu': zipTable(t, 'LepStudyMu'),
                                  'El': zipTable(t, 'LepStudyEl')}, depth_limit=1))
    return ak.concatenate(chunks), (total if sumw is None else sumw)


TRIGGER_SETS = {
    13: {'Mu50': ['HLT_Mu50'], 'Mu50|Cascade100|TkMu100': ['HLT_Mu50', 'HLT_CascadeMu100', 'HLT_HighPtTkMu100'],
         'IsoMu24|Mu50|Cascade100|TkMu100': ['HLT_IsoMu24', 'HLT_Mu50', 'HLT_CascadeMu100', 'HLT_HighPtTkMu100']},
    # EGM-recommended 2022 paths (single isolated Ele30; Photon200 for electrons above 300 GeV; non-isolated Ele115 and Ele50_PFJet165;
    # double Ele23_Ele12 and DoubleEle33), then the others stored in the production.
    11: {'Ele30': ['HLT_Ele30_WPTight_Gsf'], 'Ele30|Photon200': ['HLT_Ele30_WPTight_Gsf', 'HLT_Photon200'],
         '+Ele115': ['HLT_Ele30_WPTight_Gsf', 'HLT_Photon200', 'HLT_Ele115_CaloIdVT_GsfTrkIdT'],
         '+Ele50_PFJet165': ['HLT_Ele30_WPTight_Gsf', 'HLT_Photon200', 'HLT_Ele115_CaloIdVT_GsfTrkIdT',
                             'HLT_Ele50_CaloIdVT_GsfTrkIdT_PFJet165'],
         '+Ele23_Ele12|DoubleEle33': ['HLT_Ele30_WPTight_Gsf', 'HLT_Photon200', 'HLT_Ele115_CaloIdVT_GsfTrkIdT',
                                      'HLT_Ele50_CaloIdVT_GsfTrkIdT_PFJet165', 'HLT_Ele23_Ele12_CaloIdL_TrackIdL_IsoVL',
                                      'HLT_DoubleEle33_CaloIdL_MW'],
         'all stored paths': ['HLT_Ele30_WPTight_Gsf', 'HLT_Ele32_WPTight_Gsf', 'HLT_Ele35_WPTight_Gsf', 'HLT_Photon175',
                              'HLT_Photon200', 'HLT_Ele115_CaloIdVT_GsfTrkIdT', 'HLT_Ele135_CaloIdVT_GsfTrkIdT',
                              'HLT_Ele50_CaloIdVT_GsfTrkIdT_PFJet165', 'HLT_Ele23_Ele12_CaloIdL_TrackIdL_IsoVL',
                              'HLT_Ele23_Ele12_CaloIdL_TrackIdL_IsoVL_DZ', 'HLT_DoubleEle33_CaloIdL_MW']}}
PT_EDGES = [0, 30, 50, 100, 200, 400, 1000]


def triggerAdd(totals, events, accept):
    """Add the trigger-set counts of one chunk to `totals`: {flavour: (den, den2, {set: num})} and {('note', flavour): {set: missing paths}}."""
    genz = events['GenZ']
    lead = np.maximum(genz['dressm_pt'], genz['dressp_pt'])
    have = set(events['HLT'].fields)
    for flavour, sets in TRIGGER_SETS.items():
        usable = {n: [p for p in ps if p in have] for n, ps in sets.items()}
        for n in sets:
            if usable[n] != sets[n]:
                totals.setdefault(('note', flavour), {}).setdefault(n, [p for p in sets[n] if p not in have])
        usable = {n: ps for n, ps in usable.items() if ps}
        den, den2, num = triggerCounts(events, accept[flavour], usable, lead, PT_EDGES)
        old = totals.get(flavour)
        totals[flavour] = (den, den2, num) if old is None else (
            old[0] + den, old[1] + den2, {n: old[2].get(n, 0) + v for n, v in num.items()})


def triggerReport(chunks):
    """Print the efficiency of the trigger sets against the leading dressed gen lepton pt, for the events in `accept` per flavour;
    `chunks` yields (events, accept) and the counts are summed."""
    totals = {}
    for events, accept in chunks:
        triggerAdd(totals, events, accept)
    for flavour in TRIGGER_SETS:
        for n, missing in totals.get(('note', flavour), {}).items():
            print('  note: %s lacks %s in the sample (the bits were not stored); left out' % (n, missing))
        print('flavour %d: efficiency vs leading dressed gen lepton pt, bins %s' % (flavour, PT_EDGES))
        for name, (eff, err) in efficiencies(*totals[flavour]).items():
            print('  %-28s %s' % (name, '  '.join('%.3f+-%.3f' % (e, d) for e, d in zip(eff, err))))


def writeJson(path, sample, files, sumw0, names, flav, acceptance, size):
    """All the numbers of the step-2 results for one sample in one pass; the sums add up over samples' chunks."""
    parts, trig, res, sumw, nEvents = {}, {}, {}, 0.0, 0
    for events, total in chunked(files, size):
        sumw += total
        nEvents += len(events['weight'])
        accept = acceptance(events)
        for r in summarize(events, 1.0, names, accept, flav):
            acc = parts.setdefault(r['variant'], {k: r[k] for k in ('variant', 'flavour')})
            for k in ('den', 'true', 'wrong', 'notLepton'):
                acc[k] = acc.get(k, 0.0) + r[k]
                acc[k + '2'] = acc.get(k + '2', 0.0) + r[k + '2']
        triggerAdd(trig, events, accept)
        for name, h in resolutionHists(events, names, flav).items():
            old = res.get(name)
            res[name] = h if old is None else {k: old[k] + h[k] for k in h}
    sumw = sumw if sumw0 is None else sumw0
    out = {'sample': sample, 'sumw': sumw, 'nEvents': nEvents, 'ptEdges': PT_EDGES,
           'rows': [withRates(r, sumw) for r in parts.values()],
           'trigger': {str(f): {'den': t[0].tolist(), 'den2': t[1].tolist(), 'num': {n: np.asarray(v).tolist() for n, v in t[2].items()},
                                'note': trig.get(('note', f), {})} for f, t in trig.items() if not isinstance(f, tuple)},
           'resolution': {n: {'n': int(h['n']), 'pt': list(histQuantiles(h['pt'])), 'mass': list(histQuantiles(h['mass']))}
                          for n, h in res.items()}}
    with open(path, 'w') as f:
        json.dump(out, f)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--variants', required=True, help='ZX_careful_step2.yaml')
    ap.add_argument('--sample', required=True)
    ap.add_argument('files', nargs='*', help='NANO files (or use --merged)')
    ap.add_argument('--merged', help='merged/ directory of merge.py: its sample.json gives the files and the sum of weights')
    ap.add_argument('--csv')
    ap.add_argument('--trigger', action='store_true', help='print the trigger-set efficiencies and stop')
    ap.add_argument('--json', help='one pass over the sample that writes the summary sums, trigger counts and resolution histograms')
    args = ap.parse_args()
    variants = yaml.safe_load(open(args.variants))['variants']
    names = [v['name'] for v in variants]
    flav = [0 if v['name'].startswith('mu_') else 1 for v in variants]
    files, sumw0 = args.files, None
    if args.merged:
        info = json.load(open(os.path.join(args.merged, 'sample.json')))
        files, sumw0 = info['nanoFiles'], info['genEventSumw']
    if not files:
        ap.error('no input files')
    size = 5

    def acceptance(events):
        return {13: inAcceptance(events['GenZ'], 13, (5, 5), 2.5), 11: inAcceptance(events['GenZ'], 11, (5, 5), 2.5)}

    if args.json:
        writeJson(args.json, args.sample, files, sumw0, names, flav, acceptance, size)
        return
    if args.trigger:
        triggerReport((ev, acceptance(ev)) for ev, _ in chunked(files, size))
        return
    parts, sumw = {}, 0.0
    for events, total in chunked(files, size):
        sumw += total
        for r in summarize(events, 1.0, names, acceptance(events), flav):
            acc = parts.setdefault(r['variant'], {k: r[k] for k in ('variant', 'flavour')})
            for k in ('den', 'true', 'wrong', 'notLepton'):
                acc[k] = acc.get(k, 0.0) + r[k]
                acc[k + '2'] = acc.get(k + '2', 0.0) + r[k + '2']
    rows = [withRates(r, sumw if sumw0 is None else sumw0) for r in parts.values()]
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
