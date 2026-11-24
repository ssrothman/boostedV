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
import gzip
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


def pairRows(events, flavour, derived=()):
    """The pair rows of the variants of `flavour` (0 muon, 1 electron) with the category of each, as an awkward record array
    (event axis kept): variant, category, the pair's pt, eta, phi, mass, the leading and subleading candidate (fields L, S), the
    per-pair isolation columns, and `nominal` (the pair passes the nominal lepton thresholds and mass window of NOMINAL, WINDOW).
    `derived` is a list of (variant index, base variant index, predicate): for each, the base variant's pairs that pass
    predicate(rows) are added as variant `index` (a pair-level cut after the pair choice, so an event with another pair that would
    pass is not recovered)."""
    var = events['Var']
    cand = events['Mu'] if flavour == 0 else events['El']
    rows = var[var['flavour'] == flavour]
    lead, sub = cand[rows['lead']], cand[rows['sub']]
    genz = events['GenZ']
    cat = pairCategory(lead['genClass'], sub['genClass'], lead['genPt'], sub['genPt'], genz['found'],
                       genz['postm_pt'], genz['postp_pt'])
    nom = NOMINAL[13 if flavour == 0 else 11]
    nominal = (lead['pt'] >= nom['lead']) & (sub['pt'] >= nom['sub']) & (rows['mass'] > WINDOW[0]) & (rows['mass'] < WINDOW[1])
    keep = [f for f in ('pt', 'dxy', 'dz') if f in cand.fields]     # only what the derived selections read, to bound the memory
    asRecord = lambda c: ak.zip({f: c[f] for f in keep}, depth_limit=2)
    rows = ak.with_field(ak.with_field(ak.with_field(ak.with_field(rows, cat, 'category'), nominal, 'nominal'), asRecord(lead), 'L'), asRecord(sub), 'S')
    extra = []
    for index, base, predicate in derived:
        chosen = rows[rows['variant'] == base]
        if ak.sum(ak.num(chosen)) == 0:
            continue
        extra.append(ak.with_field(chosen[predicate(chosen)], index, 'variant'))
    return ak.concatenate([rows] + extra, axis=1) if extra else rows


def ipPass(rows):
    """Both leptons of each pair have |dxy| < 0.2 cm and |dz| < 0.5 cm (the cuts of the high-pT muon ID)."""
    return ((abs(rows['L']['dxy']) < 0.2) & (abs(rows['L']['dz']) < 0.5) & (abs(rows['S']['dxy']) < 0.2) & (abs(rows['S']['dz']) < 0.5))


def isoPass(rows, cut, partner):
    """Both leptons' relative PF isolation (cone 0.4, deltaBeta) is below `cut`; with `partner` the PF candidates within 0.1 of the
    other lepton of the pair are left out of the cone."""
    suffix = 'IsoNoPartner' if partner else 'Iso'
    return (rows['lead' + suffix] < cut) & (rows['sub' + suffix] < cut)


def derivedSpecs():
    """(name, base variant, predicate) of the selections evaluated offline on the stored pairs of a variant: the impact-parameter cut
    on other baselines, and the PF-isolation cut with and without the partner lepton in the cone."""
    specs = [(base + '+ip', base, ipPass) for base in ('mu_id_loose', 'mu_id_medium', 'mu_loose_MiniIsoLoose', 'mu_highpt_MiniIsoLoose')]
    specs += [(base + '+ip', base, ipPass) for base in ('el_id33_medium', 'el_source_M_smeared_dressFsr')]
    for base in ('mu_id_loose', 'mu_id_highpt'):
        for cut in (0.25, 0.15):
            for partner in (False, True):
                specs.append(('%s+ip+pfIso%d%s' % (base, round(100 * cut), 'NP' if partner else ''), base,
                              lambda r, cut=cut, partner=partner: ipPass(r) & isoPass(r, cut, partner)))
    for base, withIp in (('mu_loose_MiniIsoLoose', True), ('mu_highpt_MiniIsoLoose', False), ('el_id_medium', False)):
        nom = NOMINAL[13 if base.startswith('mu_') else 11]
        for half in (10, 15, 20, 25, 30):
            specs.append(('%s%s+win%d' % (base, '+ip' if withIp else '', half), base,
                          lambda r, half=half, nom=nom, withIp=withIp: windowPass(r, half, nom) & (ipPass(r) if withIp else True)))
    return specs


def windowPass(rows, half, nom):
    """The pair's mass is within `half` GeV of the Z mass and its leptons pass the nominal thresholds `nom` (the selections of the window
    scan share the thresholds, so that only the window changes)."""
    return ((abs(rows['mass'] - 91.1876) < half) & (rows['L']['pt'] >= nom['lead']) & (rows['S']['pt'] >= nom['sub']))


def expandDerived(names, flavourOfVariant):
    """(names, flavourOfVariant, derived) with the derived selections of derivedSpecs appended; `derived` is the list of
    (index, base index, predicate) for pairRows. Specs whose base is not among `names` are skipped."""
    names, flavourOfVariant, derived = list(names), list(flavourOfVariant), []
    for name, base, predicate in derivedSpecs():
        if base not in names or name in names:
            continue
        derived.append((len(names), names.index(base), predicate))
        flavourOfVariant.append(flavourOfVariant[names.index(base)])
        names.append(name)
    return names, flavourOfVariant, derived


def summarize(events, sumw, variantNames, accept, flavourOfVariant, derived=()):
    """One dict per variant: weighted den, true, wrong, notLepton (with sums of squares, suffix 2) and the rates."""
    w = events['weight']
    out = []
    for flavour, label in ((0, 13), (1, 11)):
        rows = pairRows(events, flavour, derived)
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


def chunked(files, step):
    """Yield (events, sum of generator weights) of consecutive slices of `step` entries of each file, to bound the memory; the sum of
    weights of a file (Runs tree) comes with its first slice and is 0 for the others."""
    for f in files:
        kw = {'handler': uproot.source.xrootd.XRootDSource} if f.startswith('root://') else {}
        with uproot.open(f, **kw) as root:
            n = root['Events'].num_entries
            total = float(np.sum(root['Runs']['genEventSumw'].array(library='np')))
            for start in range(0, max(n, 1), step):
                yield loadSlice(root, start, min(start + step, n)), total if start == 0 else 0.0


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


def resolutionValues(events, variantNames, flavourOfVariant, derived=()):
    """Per variant, for true pairs, (name, (reco - gen) / gen of the pair pt, the same of the mass) against the dressed gen pair."""
    genPt, genMass = dressedPair(events['GenZ'])
    for flavour in (0, 1):
        rows = pairRows(events, flavour, derived)
        for v, name in enumerate(variantNames):
            if flavourOfVariant[v] != flavour:
                continue
            mine = rows[(rows['variant'] == v) & (rows['category'] == 0)]
            has = ak.num(mine) > 0
            r = ak.firsts(mine[has])
            yield name, ak.to_numpy((r['pt'] - genPt[has]) / genPt[has]), ak.to_numpy((r['mass'] - genMass[has]) / genMass[has])


def resolution(events, variantNames, flavourOfVariant, derived=()):
    """Per variant, for true pairs: (reco - gen) / gen of the pair pt and mass against the dressed gen pair; median and robust width."""
    out = []
    for name, dpt, dm in resolutionValues(events, variantNames, flavourOfVariant, derived):
        rec = {'variant': name, 'n': len(dpt)}
        rec['ptMedian'], rec['ptWidth'] = robustWidth(dpt)
        rec['massMedian'], rec['massWidth'] = robustWidth(dm)
        out.append(rec)
    return out


RES_EDGES = np.linspace(-1.0, 1.0, 2001)


def resolutionHists(events, variantNames, flavourOfVariant, derived=()):
    """{variant: {'n', 'pt', 'mass'}}: unweighted counts of the relative differences in RES_EDGES (out-of-range values in the end bins);
    they add up over chunks."""
    out = {}
    for name, dpt, dm in resolutionValues(events, variantNames, flavourOfVariant, derived):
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


def zipTable(tree, prefix, start=None, stop=None):
    """The columns <prefix>_<field> of a NANO tree as an array of records (event axis kept), for the entries [start, stop)."""
    names = [k for k in tree.keys() if k.startswith(prefix + '_')]
    arrays = tree.arrays(names, library='ak', entry_start=start, entry_stop=stop)
    return ak.zip({k[len(prefix) + 1:]: arrays[k] for k in names})


def loadSlice(root, start, stop):
    """The events [start, stop) of an open NANO file from leptonStudy_cfg.py as a record array."""
    t = root['Events']
    return ak.zip({'weight': t['Generator_weight'].array(library='ak', entry_start=start, entry_stop=stop),
                   'GenZ': zipTable(t, 'GenZ', start, stop), 'HLT': zipTable(t, 'HLTBits', start, stop),
                   'Var': zipTable(t, 'LepStudyVar', start, stop), 'Mu': zipTable(t, 'LepStudyMu', start, stop),
                   'El': zipTable(t, 'LepStudyEl', start, stop)}, depth_limit=1)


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
         'all unprescaled': ['HLT_Ele30_WPTight_Gsf', 'HLT_Ele32_WPTight_Gsf', 'HLT_Ele35_WPTight_Gsf',
                             'HLT_Photon200', 'HLT_Ele115_CaloIdVT_GsfTrkIdT', 'HLT_Ele135_CaloIdVT_GsfTrkIdT',
                             'HLT_Ele50_CaloIdVT_GsfTrkIdT_PFJet165', 'HLT_Ele23_Ele12_CaloIdL_TrackIdL_IsoVL',
                             'HLT_Ele23_Ele12_CaloIdL_TrackIdL_IsoVL_DZ', 'HLT_DoubleEle33_CaloIdL_MW'],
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


# ---- Counts in bins of the dilepton pt (and of the lepton pt), the inputs of the step-2 plots. All additive over chunks. ----
PTLL_EDGES = np.array([0, 25, 50, 75, 100, 150, 200, 300, 400, 600, 1000.0])
PTL_EDGES = np.array([5, 10, 20, 30, 50, 100, 200, 400, 1000.0])
NOMINAL = {13: {'lead': 27.0, 'sub': 15.0}, 11: {'lead': 35.0, 'sub': 15.0}}   # nominal lepton thresholds (electrons: the production's 35 GeV)
RECO_ACCEPT = {13: ((27, 15), 2.4, False), 11: ((35, 15), 2.5, True)}   # thresholds, |eta| max, ECAL barrel-endcap gap
WINDOW = (91.1876 - 20.0, 91.1876 + 20.0)
REL_EDGES, DR_EDGES, ANGLE_EDGES = np.linspace(-0.4, 0.4, 401), np.linspace(0, 0.2, 801), np.linspace(-0.1, 0.1, 801)
LEVELS = ('hard', 'post', 'dress')   # generator lepton levels: pre-radiation, post-radiation (undressed), dressed
QUANTITY_EDGES = {'lepPt': REL_EDGES, 'lepDR': DR_EDGES, 'pairPt': REL_EDGES, 'pairMass': REL_EDGES, 'pairDR': DR_EDGES,
                  'pairAngle': ANGLE_EDGES}


def setElectronLead(lead):
    """Set the leading electron threshold of the nominal pair and of the reco-level acceptance."""
    NOMINAL[11]['lead'] = lead
    RECO_ACCEPT[11] = ((lead, RECO_ACCEPT[11][0][1]), *RECO_ACCEPT[11][1:])


def recoAcceptance(genz, flavour, leadMin=None):
    """Events whose dressed generator leptons pass the kinematic cuts of the nominal pair of the flavour (thresholds, |eta|, ECAL gap on
    the generator eta, mass window), the denominator that matches the reco-level acceptance; `leadMin` replaces the leading threshold."""
    (lead, sub), etaMax, gap = RECO_ACCEPT[flavour]
    lead = lead if leadMin is None else leadMin
    ok = inAcceptance(genz, flavour, (lead, sub), etaMax)
    mass = dressedPair(genz)[1]
    ok = ok & (mass > WINDOW[0]) & (mass < WINDOW[1])
    if gap:
        for e in (genz['dressm_eta'], genz['dressp_eta']):
            ok = ok & ~((abs(e) > 1.4442) & (abs(e) < 1.566))
    return ok


def clipTo(x, edges):
    """Values outside the edges go to the end bins."""
    return np.clip(x, edges[0], np.nextafter(edges[-1], edges[0]))


def binHist(x, w, edges=PTLL_EDGES):
    return np.histogram(clipTo(x, edges), edges, weights=w)[0]


def addCounts(total, new):
    """Add the nested dict of arrays `new` to `total` in place."""
    for k, v in new.items():
        if isinstance(v, dict):
            addCounts(total.setdefault(k, {}), v)
        elif isinstance(v, list):
            if total.setdefault(k, v) != v:
                raise ValueError('%s differs between chunks' % k)
        else:
            total[k] = total[k] + v if k in total else v
    return total


def binnedSummary(events, names, accept, flavourOfVariant, acceptReco, derived=()):
    """{variant: {den, true: against the dressed generator pair pt; wrong, notLepton: against the reco pair pt; each with a '2' sum of
    squared weights}} in PTLL_EDGES. denReco and trueReco are den and true for the events in `acceptReco` (the reco-level acceptance)
    with, for trueReco and for wrongReco and notLeptonReco (wrong and notLepton), the pair passing the nominal thresholds and window."""
    w = ak.to_numpy(events['weight'])
    genPt = ak.to_numpy(dressedPair(events['GenZ'])[0])
    out = {}
    for flavour, label in ((0, 13), (1, 11)):
        rows = pairRows(events, flavour, derived)
        den = ak.to_numpy(accept[label])
        denReco = ak.to_numpy(acceptReco[label])
        for v, name in enumerate(names):
            if flavourOfVariant[v] != flavour:
                continue
            mine = rows[rows['variant'] == v]
            has = ak.to_numpy(ak.num(mine) > 0)
            cat = ak.to_numpy(ak.fill_none(ak.firsts(mine['category']), -1))
            recoPt = ak.to_numpy(ak.fill_none(ak.firsts(mine['pt']), 0.0))
            nominal = has & ak.to_numpy(ak.fill_none(ak.firsts(mine['nominal']), False))
            rec = {}
            for key, mask, x in (('den', den, genPt), ('true', den & (cat == 0), genPt), ('denReco', denReco, genPt),
                                 ('trueReco', denReco & (cat == 0) & nominal, genPt), ('wrong', has & (cat == 1), recoPt),
                                 ('notLepton', has & (cat == 2), recoPt), ('wrongReco', nominal & (cat == 1), recoPt),
                                 ('notLeptonReco', nominal & (cat == 2), recoPt)):
                rec[key], rec[key + '2'] = binHist(x[mask], w[mask]), binHist(x[mask], w[mask] ** 2)
            out[name] = rec
    return out


def triggerBinned(events, accept):
    """Per flavour (13, 11), for the events in the reco acceptance, in bins of the dressed generator pair pt: weighted denominator and
    its squared weights, the weighted and raw joint counts of the paths ([bin, i, j]: paths i and j both fired; the diagonal is the
    count of the path) and the counts of the OR sets of TRIGGER_SETS."""
    w0 = ak.to_numpy(events['weight'])
    x0 = ak.to_numpy(dressedPair(events['GenZ'])[0])
    have = set(events['HLT'].fields)
    out = {}
    nb = len(PTLL_EDGES) - 1
    for flavour, sets in TRIGGER_SETS.items():
        paths = sorted({p for ps in sets.values() for p in ps if p in have})
        mask = ak.to_numpy(accept[flavour])
        w, x = w0[mask], x0[mask]
        fired = np.stack([ak.to_numpy(events['HLT'][p])[mask].astype(bool) for p in paths], axis=1)
        idx = np.clip(np.searchsorted(PTLL_EDGES, x, side='right') - 1, 0, nb - 1)
        rec = {'den': np.bincount(idx, w, nb), 'den2': np.bincount(idx, w * w, nb),
               'joint': np.zeros((nb, len(paths), len(paths))), 'jointRaw': np.zeros((nb, len(paths), len(paths)))}
        for b in range(nb):
            f = fired[idx == b].astype(float)
            rec['joint'][b] = (f * w[idx == b, None]).T @ f
            rec['jointRaw'][b] = f.T @ f
        rec['sets'] = {}
        for n, ps in sets.items():
            ps = [p for p in ps if p in have]
            if ps:
                any_ = fired[:, [paths.index(p) for p in ps]].any(axis=1)
                rec['sets'][n] = np.bincount(idx, w * any_, nb)
        out[str(flavour)] = rec
        out[str(flavour)]['paths'] = paths
    return out


FINE_EDGES = np.concatenate([[10.0, 15.0], np.arange(20.0, 46.0), [47.0, 50.0, 55.0, 60.0, 70.0, 80.0, 100.0, 150.0, 200.0, 400.0, 1000.0]])


def triggerFine(events):
    """Per flavour (13, 11): the efficiency counts of every path and OR set of TRIGGER_SETS in bins of the leading dressed generator
    lepton pt (FINE_EDGES), for the events that pass the nominal acceptance except for the leading threshold (which is lowered to 10 GeV
    to see the turn-on): subleading threshold, |eta|, ECAL gap and mass window. Weighted counts, additive over chunks."""
    w0 = ak.to_numpy(events['weight'])
    genz = events['GenZ']
    x0 = ak.to_numpy(np.maximum(genz['dressm_pt'], genz['dressp_pt']))
    have = set(events['HLT'].fields)
    nb = len(FINE_EDGES) - 1
    out = {}
    for flavour, sets in TRIGGER_SETS.items():
        paths = sorted({p for ps in sets.values() for p in ps if p in have})
        mask = ak.to_numpy(recoAcceptance(genz, flavour, leadMin=FINE_EDGES[0]))
        w, x = w0[mask], x0[mask]
        fired = np.stack([ak.to_numpy(events['HLT'][p])[mask].astype(bool) for p in paths], axis=1)
        idx = np.clip(np.searchsorted(FINE_EDGES, x, side='right') - 1, 0, nb - 1)
        rec = {'den': np.bincount(idx, w, nb), 'den2': np.bincount(idx, w * w, nb),
               'num': {p: np.bincount(idx, w * fired[:, i], nb) for i, p in enumerate(paths)}, 'sets': {}}
        for n, ps in sets.items():
            ps = [p for p in ps if p in have]
            if ps:
                rec['sets'][n] = np.bincount(idx, w * fired[:, [paths.index(p) for p in ps]].any(axis=1), nb)
        out[str(flavour)] = rec
    return out


# ---- Per-lepton counts (production with storeAll sources: every candidate of the source is in the table) ----
def _ip(c):
    return (abs(c['dxy']) < 0.2) & (abs(c['dz']) < 0.5)


LEPTON_SELECTIONS = {
    13: {'candidate': lambda c: np.ones(len(c['pt']), dtype=bool), 'loose': lambda c: c['idLoose'] > 0.5, 'medium': lambda c: c['idMedium'] > 0.5,
         'tight': lambda c: c['idTight'] > 0.5, 'highpt': lambda c: c['idGlobalHighPt'] > 0.5, 'trkhighpt': lambda c: c['idTrkHighPt'] > 0.5,
         'loose+ip': lambda c: (c['idLoose'] > 0.5) & _ip(c), 'medium+ip': lambda c: (c['idMedium'] > 0.5) & _ip(c),
         'loose+ip+miniLoose': lambda c: (c['idLoose'] > 0.5) & _ip(c) & (c['isoMiniLoose'] > 0.5),
         'loose+ip+pfLoose': lambda c: (c['idLoose'] > 0.5) & _ip(c) & (c['isoPFLoose'] > 0.5),
         'highpt+miniLoose': lambda c: (c['idGlobalHighPt'] > 0.5) & (c['isoMiniLoose'] > 0.5),
         'highpt+tkLoose': lambda c: (c['idGlobalHighPt'] > 0.5) & (c['isoTkLoose'] > 0.5)},
    11: {'candidate': lambda c: np.ones(len(c['pt']), dtype=bool), 'veto': lambda c: c['cbVeto'] > 0.5, 'loose': lambda c: c['cbLoose'] > 0.5,
         'medium': lambda c: c['cbMedium'] > 0.5, 'tight': lambda c: c['cbTight'] > 0.5, 'mvaIso80': lambda c: c['mvaIso80'] > 0.5,
         'mvaNoIso80': lambda c: c['mvaNoIso80'] > 0.5, 'medium+ip': lambda c: (c['cbMedium'] > 0.5) & _ip(c),
         'loose+ip': lambda c: (c['cbLoose'] > 0.5) & _ip(c)}}


def perLepton(events, sourceIndex, flavours=(13, 11)):
    """Per flavour (13, 11) the weighted counts, in bins of the lepton pT (PTL_EDGES), of the candidates of the source `sourceIndex[flavour]`
    (a `storeAll` source: every candidate is in the table) that pass each selection of LEPTON_SELECTIONS, with their sums of squared weights:
      prompt     candidates matched to a prompt lepton of the flavour (genClass 1 or 2), against the matched generator pT
      nonprompt  the other candidates (no match, non-prompt, other flavour), against the reco pT
      gen        the generator leptons of the Z -> ll of the flavour inside the acceptance (|eta|, ECAL gap), against the dressed pT:
                 `den`, `reco` (a Z-class candidate matches the generator lepton) and, per selection, those that also pass it.
    All additive over chunks."""
    out = {}
    w = events['weight']
    for flavour, label in ((0, 13), (1, 11)):
        if label not in flavours:
            continue
        cand = (events['Mu'] if flavour == 0 else events['El'])
        cand = cand[cand['source'] == sourceIndex[label]]
        weight = ak.to_numpy(ak.flatten(ak.broadcast_arrays(w, cand['pt'])[0]))
        flat = {f: ak.to_numpy(ak.flatten(cand[f])) for f in cand.fields}
        prompt = (flat['genClass'] >= CLASS_Z) & (flat['genClass'] <= CLASS_PROMPT)
        masks = {n: f(flat) for n, f in LEPTON_SELECTIONS[label].items()}
        rec = {'prompt': {}, 'nonprompt': {}, 'gen': {}}
        for kind, sel, x in (('prompt', prompt, flat['genPt']), ('nonprompt', ~prompt, flat['pt'])):
            for name, m in masks.items():
                k = sel & m
                rec[kind][name] = binHist(x[k], weight[k], PTL_EDGES)
                rec[kind][name + '2'] = binHist(x[k], weight[k] ** 2, PTL_EDGES)
        genz = events['GenZ']
        accepted = genz['found'] & (genz['flavour'] == label)
        for sign in ('m', 'p'):
            gpt, geta = genz['dress%s_pt' % sign], genz['dress%s_eta' % sign]
            ok = accepted & (gpt >= PTL_EDGES[0]) & (abs(geta) < (2.4 if label == 13 else 2.5))
            if label == 11:
                ok = ok & ~((abs(geta) > 1.4442) & (abs(geta) < 1.566))
            near = (cand['genClass'] == CLASS_Z) & isClose(cand['genPt'], genz['post%s_pt' % sign])
            ev = ak.to_numpy(ok)
            x, wt = ak.to_numpy(gpt)[ev], ak.to_numpy(w)[ev]
            rec['gen'].setdefault('den', 0)
            rec['gen']['den'] = rec['gen']['den'] + binHist(x, wt, PTL_EDGES)
            for name, f in (('reco', None), *LEPTON_SELECTIONS[label].items()):
                if f is None:
                    found = ak.any(near, axis=1)
                else:
                    # the selection function works on flat columns: evaluate it on the jagged candidates through their flat copy
                    passing = ak.unflatten(f(flat), ak.num(cand['pt']))
                    found = ak.any(near & passing, axis=1)
                rec['gen'][name] = rec['gen'].get(name, 0) + binHist(x, wt * ak.to_numpy(found)[ev], PTL_EDGES)
        out[str(label)] = rec
    return out


def vec3(pt, eta, phi):
    return pt * np.cos(phi), pt * np.sin(phi), pt * np.sinh(eta)


def pairKinematics(a, b):
    """pt, eta, phi, mass of the sum of two massless 3-vectors a, b (each a tuple of x, y, z arrays)."""
    px, py, pz = a[0] + b[0], a[1] + b[1], a[2] + b[2]
    energy = np.sqrt(sum(c ** 2 for c in a)) + np.sqrt(sum(c ** 2 for c in b))
    pt = np.hypot(px, py)
    return pt, np.arcsinh(pz / np.maximum(pt, 1e-9)), np.arctan2(py, px), np.sqrt(np.maximum(energy ** 2 - px ** 2 - py ** 2 - pz ** 2, 0))


def openingAngle(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    norm = np.sqrt(sum(c ** 2 for c in a)) * np.sqrt(sum(c ** 2 for c in b))
    return np.arccos(np.clip(dot / np.maximum(norm, 1e-9), -1, 1))


def deltaPhi(a, b):
    return (a - b + np.pi) % (2 * np.pi) - np.pi


def hist2(binValue, binEdges, value, edges):
    """Counts [bin, value bin] with out-of-range values in the end bins."""
    return np.histogram2d(clipTo(binValue, binEdges), clipTo(value, edges), [binEdges, edges])[0]


def resolutionBinned(events, names, flavourOfVariant, selected, derived=()):
    """{variant: {level: {quantity: counts[bin, value]}}} for true pairs of the variants in `selected` (the leptons' dressPt, dressEta
    and dressPhi when the candidate table has them, else pt, eta and phi): lepton pt (relative) and
    DeltaR(reco, gen) of the leptons in bins of the dressed generator lepton pt; pair pt and mass (relative), DeltaR of the pair axes
    (direction of the 3-momentum) and the difference of the lab-frame opening angle (reco - gen) in bins of the dressed generator pair
    pt; against the generator leptons of each level of LEVELS."""
    out = {}
    for flavour in (0, 1):
        rows = pairRows(events, flavour, derived)
        cands = events['Mu'] if flavour == 0 else events['El']
        for v, name in enumerate(names):
            if flavourOfVariant[v] != flavour or name not in selected:
                continue
            mine = rows[(rows['variant'] == v) & (rows['category'] == 0)]
            has = ak.to_numpy(ak.num(mine) > 0)
            r = ak.firsts(mine[has])
            cand = cands[has]
            lepton = [ak.firsts(cand[ak.to_numpy(r[k])[:, None]]) for k in ('lead', 'sub')]
            keys = {'pt': 'dressPt', 'eta': 'dressEta', 'phi': 'dressPhi'} if 'dressPt' in cands.fields else {k: k for k in ('pt', 'eta', 'phi')}
            reco = [{k: ak.to_numpy(l[v]).astype(float) for k, v in keys.items()} | {'genPt': ak.to_numpy(l['genPt']).astype(float)} for l in lepton]
            gen = events['GenZ'][has]
            g = lambda level, sign, k: ak.to_numpy(gen['%s%s_%s' % (level, sign, k)]).astype(float)
            # the lepton of each reco lepton: the generator negative lepton when its post-radiation pt matches
            negative = [np.abs(x['genPt'] - g('post', 'm', 'pt')) <= RTOL * g('post', 'm', 'pt') for x in reco]
            recoPair = [ak.to_numpy(r[k]).astype(float) for k in ('pt', 'eta', 'phi', 'mass')]
            recoAngle = openingAngle(vec3(*[reco[0][k] for k in ('pt', 'eta', 'phi')]), vec3(*[reco[1][k] for k in ('pt', 'eta', 'phi')]))
            dressedPt = dressedPair(gen)[0]
            dressedPt = ak.to_numpy(dressedPt).astype(float)
            res = {}
            for level in LEVELS:
                q = {k: 0.0 for k in QUANTITY_EDGES}
                for i, x in enumerate(reco):
                    pick = lambda k: np.where(negative[i], g(level, 'm', k), g(level, 'p', k))
                    gpt, geta, gphi = pick('pt'), pick('eta'), pick('phi')
                    binPt = np.where(negative[i], g('dress', 'm', 'pt'), g('dress', 'p', 'pt'))
                    ok = gpt > 0
                    q['lepPt'] = q['lepPt'] + hist2(binPt[ok], PTL_EDGES, ((x['pt'] - gpt) / gpt)[ok], REL_EDGES)
                    dr = np.hypot(x['eta'] - geta, deltaPhi(x['phi'], gphi))
                    q['lepDR'] = q['lepDR'] + hist2(binPt[ok], PTL_EDGES, dr[ok], DR_EDGES)
                gm = [vec3(g(level, s, 'pt'), g(level, s, 'eta'), g(level, s, 'phi')) for s in ('m', 'p')]
                gpt, geta, gphi, gmass = pairKinematics(*gm)
                ok = (gpt > 0) & (gmass > 0)
                q['pairPt'] = hist2(dressedPt[ok], PTLL_EDGES, ((recoPair[0] - gpt) / gpt)[ok], REL_EDGES)
                q['pairMass'] = hist2(dressedPt[ok], PTLL_EDGES, ((recoPair[3] - gmass) / gmass)[ok], REL_EDGES)
                dr = np.hypot(recoPair[1] - geta, deltaPhi(recoPair[2], gphi))
                q['pairDR'] = hist2(dressedPt[ok], PTLL_EDGES, dr[ok], DR_EDGES)
                q['pairAngle'] = hist2(dressedPt[ok], PTLL_EDGES, (recoAngle - openingAngle(*gm))[ok], ANGLE_EDGES)
                res[level] = q
            out[name] = res
    return out


def jsonDefault(x):
    if isinstance(x, np.ndarray):
        return x.tolist()
    raise TypeError(type(x))


def writeJson(path, sample, files, sumw0, names, flav, acceptance, size, derived=(), perLeptonSources=None):
    """All the numbers of the step-2 results for one sample in one pass; the sums add up over samples' chunks."""
    parts, trig, res, sumw, nEvents = {}, {}, {}, 0.0, 0
    binned = {}
    selected = [n for n in names if '_source_' in n]
    for events, total in chunked(files, size):
        sumw += total
        nEvents += len(events['weight'])
        accept = acceptance(events)
        for r in summarize(events, 1.0, names, accept, flav, derived):
            acc = parts.setdefault(r['variant'], {k: r[k] for k in ('variant', 'flavour')})
            for k in ('den', 'true', 'wrong', 'notLepton'):
                acc[k] = acc.get(k, 0.0) + r[k]
                acc[k + '2'] = acc.get(k + '2', 0.0) + r[k + '2']
        triggerAdd(trig, events, accept)
        recoAccept = {f: recoAcceptance(events['GenZ'], f) for f in (13, 11)}
        addCounts(binned, {'summary': binnedSummary(events, names, accept, flav, recoAccept, derived), 'trigger': triggerBinned(events, recoAccept),
                           'triggerFine': triggerFine(events), 'resolution': resolutionBinned(events, names, flav, selected, derived),
                           **({'perLepton': perLepton(events, perLeptonSources)} if perLeptonSources else {})})
        for name, h in resolutionHists(events, names, flav, derived).items():
            old = res.get(name)
            res[name] = h if old is None else {k: old[k] + h[k] for k in h}
        del events, accept, recoAccept   # the generator loads the next chunk before the loop variable is rebound: free this one first
    sumw = sumw if sumw0 is None else sumw0
    out = {'sample': sample, 'sumw': sumw, 'nEvents': nEvents, 'ptEdges': PT_EDGES,
           'rows': [withRates(r, sumw) for r in parts.values()],
           'trigger': {str(f): {'den': t[0].tolist(), 'den2': t[1].tolist(), 'num': {n: np.asarray(v).tolist() for n, v in t[2].items()},
                                'note': trig.get(('note', f), {})} for f, t in trig.items() if not isinstance(f, tuple)},
           'resolution': {n: {'n': int(h['n']), 'pt': list(histQuantiles(h['pt'])), 'mass': list(histQuantiles(h['mass']))}
                          for n, h in res.items()}}
    out['binned'] = {'ptllEdges': PTLL_EDGES, 'ptlEdges': PTL_EDGES, 'fineEdges': FINE_EDGES, 'edges': QUANTITY_EDGES, **binned}
    with (gzip.open(path, 'wt') if path.endswith('.gz') else open(path, 'w')) as f:
        json.dump(out, f, default=jsonDefault)


JSON_META = {'paths', 'ptllEdges', 'ptlEdges', 'fineEdges', 'edges', 'note', 'ptEdges', 'sample'}


def mergeValue(a, b, key=None):
    """Sum of two nested json values (dicts, lists of numbers, numbers); the entries named in JSON_META are taken from `a`."""
    if key in JSON_META:
        return a
    if isinstance(a, dict):
        return {k: mergeValue(a[k], b[k], k) for k in a}
    return (np.asarray(a, dtype=float) + np.asarray(b, dtype=float)).tolist() if isinstance(a, list) else a + b


def mergeJsons(parts):
    """The json of one sample from the jsons of disjoint subsets of its files (leptonStudy.py --part): all counts add; the per-variant rows are
    summed and their rates recomputed; the quantile summary `resolution` is not additive and is dropped (the histograms in `binned` are)."""
    total = parts[0]
    for q in parts[1:]:
        total = {k: (mergeValue(total[k], q[k], k) if k not in ('rows', 'resolution') else total[k]) for k in total}
        total['rows'] = [dict(a, **{key: a[key] + b[key] for key in a if key not in ('variant', 'flavour') and not key.endswith(('Rate', 'RateErr'))
                                    and key not in ('eff', 'effErr')}) for a, b in zip(total['rows'], q['rows'])]
    total['rows'] = [withRates({k: v for k, v in r.items()}, total['sumw']) for r in total['rows']]
    total['resolution'] = {}
    return total


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--variants', help='ZX_careful_step2.yaml')
    ap.add_argument('--sample')
    ap.add_argument('files', nargs='*', help='NANO files (or use --merged)')
    ap.add_argument('--merged', help='merged/ directory of merge.py: its sample.json gives the files and the sum of weights')
    ap.add_argument('--csv')
    ap.add_argument('--chunk', type=int, default=20000, help='entries per slice of a file held in memory')
    ap.add_argument('--part', nargs=2, type=int, metavar=('I', 'N'), help='only the files I, I+N, I+2N ... (its own sum of weights; merge the jsons with --merge-json)')
    ap.add_argument('--merge-json', nargs='+', metavar='JSON', help='OUT.json.gz PART.json.gz ...: add up the jsons of --part runs and stop')
    ap.add_argument('--trigger', action='store_true', help='print the trigger-set efficiencies and stop')
    ap.add_argument('--json', help='one pass over the sample that writes the summary sums, trigger counts and resolution histograms')
    ap.add_argument('--electron-lead', type=float, help='leading electron threshold [GeV] of the nominal pair and the reco-level acceptance (default 35, the first production)')
    args = ap.parse_args()
    if args.electron_lead is not None:
        setElectronLead(args.electron_lead)
    if args.merge_json:
        load = lambda f: json.load(gzip.open(f, 'rt'))
        out = mergeJsons([load(f) for f in args.merge_json[1:]])
        with gzip.open(args.merge_json[0], 'wt') as f:
            json.dump(out, f)
        return
    if not args.variants or not args.sample:
        ap.error('--variants and --sample are required')
    cfg = yaml.safe_load(open(args.variants))
    variants = cfg['variants']
    sourceNames = [x['name'] for x in cfg['sources']]
    stored = {x['name'] for x in cfg['sources'] if x.get('storeAll')}
    perLeptonSources = {13: sourceNames.index('mu_hybrid'), 11: sourceNames.index('el_smeared')} if {'mu_hybrid', 'el_smeared'} <= stored else None
    names = [v['name'] for v in variants]
    flav = [0 if v['name'].startswith('mu_') else 1 for v in variants]
    files, sumw0 = args.files, None
    if args.merged:
        info = json.load(open(os.path.join(args.merged, 'sample.json')))
        files, sumw0 = info['nanoFiles'], info['genEventSumw']
    if args.part:
        files, sumw0 = files[args.part[0]::args.part[1]], None
    if not files:
        ap.error('no input files')
    size = args.chunk

    def acceptance(events):
        return {13: inAcceptance(events['GenZ'], 13, (5, 5), 2.5), 11: inAcceptance(events['GenZ'], 11, (5, 5), 2.5)}

    if args.json:
        names, flav, derived = expandDerived(names, flav)
        writeJson(args.json, args.sample, files, sumw0, names, flav, acceptance, size, derived, perLeptonSources)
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
