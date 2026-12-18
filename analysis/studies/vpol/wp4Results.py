"""Results of the WP4 cards A, B and D on the full-simulation pilot (planning/wp4.md), one subcommand per result; each
writes result_wp4_<name>.json (anResults.writeResult; VPOL_RESULTS, default anResults.RESULTS) with its provenance and
refuses an existing file. Signal: e/mu tt l+jets at the LHE; truth: level (i) from the wp4Data truth cache.

    python3 wp4Results.py regression
        Round-4 categories (make_reco_categories.assign, deleted in b139cae: put the b139cae^ copy on PYTHONPATH) on the
        r4_ columns of every sample, against recocat_table.tex: yields per 100 fb^-1, purities, simulated counts.
    python3 wp4Results.py cats
        The card A categories (ttreco.categories, nominal and R1b) and card B's reconstruction (ttreco.recoQuantities)
        of every record row of every sample, cached as CATS/<sample>.npz (rows in T, W, R or R1b only; refuses existing
        files). Widths: R from card B (SIGMA_R); W from the correctly assigned W events of half A (even event numbers)
        of TTtoLNu2Q, fitted after a first pass with SIGMA_R (ttreco.coreGauss): result_wp4_widths.
    python3 wp4Results.py yields | cardA | cardB | migrations
        From the CATS cache: yields and purities per category and class (wp4_yields); card A's l = 3, 4 check, selection
        shifts per bin and lepton charge, efficiency maps (arrays), edge half-heights per p_T x |y| slice and azimuth
        amplitudes, each with its planted defect (wp4_cardA, .npz with the maps); card B's root, b-assignment,
        resolution and angle-correlation figures (wp4_cardB); card D's purity, stability and half-A -> B closure
        (wp4_migrations).
    python3 wp4Results.py diagnostics
        The diagnostics quoted with the surprises of cards A and B: azimuth amplitudes of the W category's parts,
        leptonic efficiency edge per charge, p_T(W_had) bias per true-p_T slice, the W p_T offset split
        (wp4_diagnostics).
    python3 wp4Results.py prodprep <jobs.txt>
        Card A's product tests per (category, bin, frame, lepton charge) of PROD_TESTS, on the inclusive sample: cell
        counts and the witness cell means to PROD/<test>.npz, the witness, its within-cell variance fraction and the
        log-link gamma summary to PROD/prep.json, one job line per test to jobs.txt.
    python3 wp4Results.py prodtest <in.npz> <out.json>
        One product test (submit_study.py job): the conditional test (ttreco.conditionalProductTest) of both tables,
        the witness plant with its checks, the power predicted from its noncentrality and over planted toys (10 with
        their own conditional null for 240 x 240, 40 for 10 x 10).
    python3 wp4Results.py prodsize <in.npz> <out.json> <nRep> <nDefect> <seed>
        The conditional test's size at a table's own occupancy (truth: its fitted product), with the parametric
        bootstrap as the planted defect.
    python3 wp4Results.py prodcollect <dir>
        The job tars of <dir> with prep.json: set-level uniformity and route per test (wp4_product_v2).
    python3 wp4Results.py switches [pilot|noskim]
        Card E3: the W category's requirements (ttreco.wRequirements) removed one at a time at reco and generator level
        on the same events: a1, a2 (held cells and weights) and the per-charge hadronic Delta(c) at 300-450 GeV, paired
        jackknife deltas and reco - generator; checks: nominal against the cached categories, the N-1 identity with
        its planted double drop, a planted azimuthal requirement, bootstrap against jackknife (wp4_switches_<sample>).
    python3 wp4Results.py closurefine
        Card E3: the R_AK8 m(tt) closure with the true columns also split below 700 GeV (wp4_closurefine).
    python3 wp4Results.py noskim
        Card E2 on the unskimmed TTtoLNu2Q (records without constituents: T'): efficiency and selection shifts of R
        without the AK8 requirement, the null of R_AK8 against the pilot's (chi2 + KS, pulls; planted neighbouring p_T
        bin), the permutation test per bin and charge (WP4_NPERM permutations, default 2000; per bin
        WP4_NPERM_BIN=<bin>:<n>,...), R against R_AK8
        (paired), the b assignment, R's migrations; .npz with R's lab efficiency maps (wp4_noskim).
    python3 wp4Results.py nullcal
        Card E2's null at the noskim size: 11 disjoint parts of the pilot's inclusive TTtoLNu2Q, R_AK8 of each against
        the rest (wp4_nullcal).
    python3 wp4Results.py nullcompare | tprime
        Card E2: the noskim null against nullcal's parts (wp4_nullcompare); card E1: T' against T on the pilot
        (wp4_tprime).
    python3 wp4Results.py qcd
        Card E4: QCD MC (20261217_vpolttsemi-wp4qcdall, GenXSecAnalyzer cross sections) per category, lepton flavour
        and charge in the isolated and non-isolated regions; the transfer factor on the common lepton phase space with
        its closure and the flavour-swap plant; the production size per category (wp4_qcd).
    python3 wp4Results.py widebkg
        Card E5: background yields and composition of the W category for the nominal window, the relaxed and removed
        window (wide-cone (a)) and the AK8 + AK4 pair (wide-cone (b)), with the nominal against wp4_yields
        (wp4_widebkg).
    python3 wp4Results.py plots
        Efficiency maps from result_wp4_cardA.npz to plots/wp4/effmaps_{lab,top} (.pdf/.png).

Environment: mambaforge dev, PYTHONPATH=analysis:analysis/studies/vpol:notes/Vpol_tt_semi_AN/scripts (plots also
simon-cmsplot/src); the coffea container for prodtest. Inputs: wp4Data (records, truth cache), all local; the
widths of switches, noskim and qcd from the committed result_wp4_widths.
"""
import argparse
import hashlib
import itertools
import os
import sys

import numpy as np

import wp4Data

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
AN = os.path.join(REPO, 'notes', 'Vpol_tt_semi_AN')


def provenance(**extra):
    files = [os.path.join(REPO, 'analysis', 'bvana', 'ttreco.py'), os.path.join(HERE, 'wp4Data.py'), __file__]
    h = hashlib.sha256(b''.join(open(f, 'rb').read() for f in files)).hexdigest()[:16]
    return dict(script='analysis/studies/vpol/wp4Results.py', argv=sys.argv[1:], sourceHash=h,
                records=wp4Data.S, truth=wp4Data.TRUTH, lhePass=wp4Data.LHE, **extra)


def write(name, result, arrays=None):
    import anResults
    os.environ.setdefault('VPOL_RESULTS', anResults.RESULTS)
    path = os.path.join(os.environ['VPOL_RESULTS'], 'result_wp4_%s.json' % name)
    if os.path.exists(path):
        raise FileExistsError(path)
    print(anResults.writeResult('wp4_' + name, result, arrays))


def regression(args):
    import make_fullsim as fs
    import make_reco_categories as mrc
    import yaml

    def load(sample, tag=None):
        try:
            d = wp4Data.loadRecords(sample, lambda k: k == 'event' or (k.startswith('r4_') and mrc.keep(k[3:])),
                                    rows=lambda z: z['r4_has'].astype(bool))
        except FileNotFoundError:
            return None
        out = {k[3:]: v for k, v in d.items() if k.startswith('r4_')}
        out['event'] = d['event']
        out['sumw'], out['nFiles'] = d['sumw'], len(np.unique(d['file']))
        return out
    fs.load = load
    xs = yaml.safe_load(open(fs.XSEC))
    data = fs.weighted('', xs)
    cats = {s: mrc.assign(d) for s, d in data.items()}
    table = {}
    for cat in ('top', 'W', 'res'):
        tot = sum(data[s]['w'][cats[s][cat][0]].sum() for s in cats)
        k, _, sig = cats['TTtoLNu2Q'][cat]
        table[cat] = dict(yield100=float(tot), purity=float(data['TTtoLNu2Q']['w'][k & sig].sum() / tot),
                          nSignal=int((k & sig).sum()))
    want = {'top': (20237, 76, 4551), 'W': (369080, 57, 61227), 'res': (433480, 43, 51870)}
    same = {c: ('%.0f' % t['yield100'], '%.0f' % (100 * t['purity']), t['nSignal']) ==
            ('%d' % want[c][0], '%d' % want[c][1], want[c][2]) for c, t in table.items()}
    print(table, same)
    write('regression', dict(meta=provenance(samples=sorted(data)), table=table, recocat=want, identical=same,
                             stitch=dict(fs.STITCH)))


SIGMA_R = dict(lep=20.7, had=17.2, W=10.3)       # card B, first measurements (R_AK8, half A)
CATS = '/uscms_data/d3/srothman/vpolgen/scratch_claude/wp4b/cats'
SAMPLES = ['TTtoLNu2Q', 'TTtoLNu2Q_Mtt-700to1000', 'TTto2L2Nu', 'TTto4Q', 'TWminustoLNu2Q', 'TbarWplustoLNu2Q',
           'TWminusto2L2Nu', 'TbarWplusto2L2Nu', 'TBbarQtoLNu-tchannel', 'TbarBQtoLNu-tchannel', 'WWtoLNu2Q', 'WZtoLNu2Q',
           'WZto2L2Q', 'WtoLNu-2Jets_PTLNu-100', 'WtoLNu-2Jets_PTLNu-200', 'WtoLNu-2Jets_PTLNu-400',
           'WtoLNu-2Jets_PTLNu-600', 'DYto2L-2Jets_PTLL-200', 'DYto2L-2Jets_PTLL-400', 'DYto2L-2Jets_PTLL-600']
CAT_COLUMNS = {'run', 'lumi', 'event', 'genWeight', 'puWeight', 'muSF_nominal', 'channelMu', 'lep_pt', 'lep_eta',
               'lep_phi', 'lep_charge', 'met_pt', 'met_phi', 'r4_has', 'V_id', 'PSWeight'} | \
    {'ak4_' + k for k in ('pt', 'eta', 'phi', 'mass', 'b', 'dRq1', 'dRq2', 'dRbHad', 'dRbLep')} | \
    {'r4_jet_' + k for k in ('pt', 'eta', 'phi', 'msoftdrop', 'tau1', 'tau2', 'tau3', 'gptWvsQCD', 'gptTopbWqq',
                             'gptQCD')} | {'r4_top3_btag_mass', 'r4_top3_btag_pt', 'r4_top3_btag_correct', 'r4_contained',
                                           'r4_dRb', 'r4_matched'}


def categorise(d, sigmaW, subjets=True):
    """Per-row cache columns of records d: recoQuantities of the nominal categories, the R1b category ('cat1b') with
    its W-pair truth flag, the truth flags of the chosen objects ('bLepOK', 'bHadOK', 'correct': card conventions).
    subjets=False: T' for records without constituents (T's 'correct' then nan)."""
    from bvana import ttreco
    if not subjets:
        # records without constituents: T' has no three-subjet W, its p_T is not reconstructed
        d = dict(d, **{k: np.full(len(d['event']), np.nan) for k in ('r4_top3_btag_pt', 'r4_top3_btag_mass')
                       if k not in d})
    q = ttreco.recoQuantities(d, ttreco.categories(d, SIGMA_R, sigmaBoosted=sigmaW, subjets=subjets))
    q1 = ttreco.recoQuantities(d, ttreco.categories(d, SIGMA_R, nb=1, sigmaBoosted=sigmaW, subjets=subjets))
    r = np.arange(len(q['cat']))
    at = lambda k, col: np.where(col >= 0, np.asarray(d[k], float)[r, np.maximum(col, 0)], np.nan)
    pair = lambda x: ((at('ak4_dRq1', x['j1']) < 0.4) & (at('ak4_dRq2', x['j2']) < 0.4)) | \
        ((at('ak4_dRq1', x['j2']) < 0.4) & (at('ak4_dRq2', x['j1']) < 0.4))
    with np.errstate(invalid='ignore'):
        q['bLepOK'] = at('ak4_dRbLep', q['bLep']) < 0.4
        q['bHadOK'] = at('ak4_dRbHad', q['bHad']) < 0.4
        top3 = d['r4_top3_btag_correct'] > 0 if subjets else np.zeros(len(r), bool)
        q['correct'] = np.where(q['cat'] == 1, top3,
                                np.where(q['cat'] == 2, d['r4_contained'].astype(bool) & (d['r4_dRb'] > 0.8),
                                         (q['cat'] == 3) & pair(q)))
        q['cat1b'], q['correct1b'] = q1['cat'], (q1['cat'] == 3) & pair(q1)
    return q


def cats(args):
    from bvana import ttreco
    os.makedirs(CATS, exist_ok=True)
    keep = lambda k: k in CAT_COLUMNS
    tt = wp4Data.loadRecords('TTtoLNu2Q', keep)
    q = categorise(tt, None)
    half = tt['event'] % 2 == 0
    good = (q['cat'] == 2) & q['bLepOK'] & q['bHadOK'] & half
    fit = {k: ttreco.coreGauss(q['mt' + k][good]) for k in ('lep', 'had')}
    sigmaW = dict(lep=float(fit['lep'][1]), had=float(fit['had'][1]))
    write('widths', dict(meta=provenance(sample='TTtoLNu2Q half A'), sigmaR=SIGMA_R, sigmaW=sigmaW,
                         meansW={k: float(v[0]) for k, v in fit.items()}, nW=int(good.sum())))
    for sample in SAMPLES:
        out = os.path.join(CATS, sample + '.npz')
        if os.path.exists(out):
            raise FileExistsError(out)
        d = tt if sample == 'TTtoLNu2Q' else wp4Data.loadRecords(sample, keep)
        q = categorise(d, sigmaW)
        m = (q['cat'] > 0) | (q['cat1b'] > 0)
        cols = {k: np.asarray(v)[m] for k, v in q.items()}
        for k in ('file', 'run', 'lumi', 'event', 'genWeight', 'puWeight', 'muSF_nominal', 'channelMu', 'lep_pt',
                  'lep_eta', 'lep_phi', 'lep_charge', 'met_pt', 'met_phi', 'r4_has', 'r4_jet_pt', 'r4_jet_eta', 'r4_jet_phi',
                  'r4_jet_msoftdrop', 'r4_jet_tau1', 'r4_jet_tau2', 'r4_jet_tau3', 'r4_jet_gptWvsQCD',
                  'r4_jet_gptTopbWqq', 'r4_jet_gptQCD', 'PSWeight', 'V_id'):
            cols[k] = d[k][m]
        cols['nano'] = cols.pop('file')            # np.savez reserves the keyword 'file'
        np.savez(out, sumw=np.array([d['sumw']]), nRows=np.array([len(d['event'])]), **cols)
        print(sample, len(d['event']), 'rows', int(m.sum()), 'in a category', flush=True)
        del d


XSEC_TT = 405.7          # pb, TTtoLNu2Q_powheg (analysis/xsec.yaml)
CAT_NAMES = {1: 'T', 2: 'W', 3: 'R'}


def loadCats(sample):
    d = dict(np.load(os.path.join(CATS, sample + '.npz')))
    d['file'] = d.pop('nano')
    return d


def ttWithCats():
    """(truth, info, cats): the stitched tt truth (wp4Data.ttTruth) with per-event columns from the category cache:
    'cat', 'cat1b', 'correct', 'correct1b', 'r4_has' (0 / False for events not in any category), and the joined cache
    rows (cats: concatenated, with 'row' the truth row)."""
    truth, info = wp4Data.ttTruth(XSEC_TT)
    C = {s: loadCats(s) for s in (wp4Data.TT, wp4Data.SLICE)}
    rows = wp4Data.joinTT(truth, C)
    keys = [k for k in C[wp4Data.TT] if k not in ('sumw', 'nRows')]
    cats = {k: np.concatenate([C[s][k] for s in (wp4Data.TT, wp4Data.SLICE)]) for k in keys}
    cats['row'] = np.concatenate(rows)
    n = len(truth['w'])
    for k, dt in (('cat', np.int8), ('cat1b', np.int8), ('correct', bool), ('correct1b', bool), ('r4_has', bool)):
        truth[k] = np.zeros(n, dt)
        truth[k][cats['row']] = cats[k]
    return truth, info, cats


def selections(t):
    """Masks over truth events of the categories on the pilot: T, W, R_AK8 (R with a reco AK8 jet), R1b_AK8."""
    return {'T': t['cat'] == 1, 'W': t['cat'] == 2, 'R_AK8': (t['cat'] == 3) & t['r4_has'],
            'R1b_AK8': (t['cat1b'] == 3) & t['r4_has']}


def kish(w):
    return float(w.sum() ** 2 / (w ** 2).sum()) if len(w) else 0.0


BOOSTED_PT = [(200, 300), (300, 450), (200, 450)]
RESOLVED_PT = [(0, 100), (100, 200), (200, 300), (300, 450), (0, 450)]
ABSY = [(0, 0.8), (0.8, 1.6), (1.6, 2.4)]
MTT_BOOSTED = [(0, 600), (600, 750), (750, np.inf)]


def bins(category):
    """(name, variable cuts) of the truth bins of a category (card A: p_T(W_had), |y(W_had)| < 2.4, m(tt); WP3 E)."""
    pts = RESOLVED_PT if category.startswith('R') else BOOSTED_PT
    out = [('pt%g-%g' % b, dict(pt=b, absy=(0, 2.4))) for b in pts]
    lo, hi = pts[-1]
    out += [('pt%g-%g_absy%g-%g' % (lo, hi, *y), dict(pt=(lo, hi), absy=y)) for y in ABSY]
    if not category.startswith('R'):
        out += [('pt%g-%g_mtt%g-%g' % (lo, hi, *m), dict(pt=(lo, hi), absy=(0, 2.4), mtt=m)) for m in MTT_BOOSTED]
    return out


CHARGES = ('lepMinus', 'lepPlus')


def chargeMask(t, q):
    """Events of lepton charge q ('lepMinus': hadronic W+, 'lepPlus'; 'all': every event)."""
    return np.ones(len(t['hadPlus']), bool) if q == 'all' else (t['hadPlus'] if q == 'lepMinus' else ~t['hadPlus'])


def inBin(t, cut):
    m = (t['Wh_pt'] >= cut['pt'][0]) & (t['Wh_pt'] < cut['pt'][1]) & (np.abs(t['Wh_y']) >= cut['absy'][0]) & \
        (np.abs(t['Wh_y']) < cut['absy'][1])
    if 'mtt' in cut:
        m &= (t['mtt'] >= cut['mtt'][0]) & (t['mtt'] < cut['mtt'][1])
    return m


def angles(t, w, frame, m=slice(None)):
    return np.arccos(np.clip(t['%s_%s_c' % (w, frame)][m].astype(float), -1, 1)), t['%s_%s_phi' % (w, frame)][m].astype(float)


def catMasks(c):
    """Masks over cache rows c: T, W, R_AK8, R1b_AK8 (as selections())."""
    return {'T': c['cat'] == 1, 'W': c['cat'] == 2, 'R_AK8': (c['cat'] == 3) & c['r4_has'],
            'R1b_AK8': (c['cat1b'] == 3) & c['r4_has']}


def yields(args):
    import make_fullsim as fs
    import yaml
    xs = yaml.safe_load(open(fs.XSEC))
    key = {s: k for s, k, _ in fs.SAMPLES}
    t, info, c = ttWithCats()
    wTT = t['w'][c['row']] * c['puWeight'] * c['muSF_nominal']
    emu = np.isin(t['lepFlav'][c['row']], (11, 13))
    table = {}
    for cname, m in catMasks(c).items():
        corr = c['correct1b'] if cname == 'R1b_AK8' else c['correct']
        cls = {'signal': m & emu & corr, 'tt_emu_other': m & emu & ~corr, 'tt_tau_correct': m & ~emu & corr,
               'tt_tau_other': m & ~emu & ~corr}
        table[cname] = {k: dict(yield100=float(wTT[v].sum()), n=int(v.sum())) for k, v in cls.items()}
    for sample in SAMPLES[2:]:
        d = loadCats(sample)
        d['sumw'] = float(d['sumw'][0])
        w = wp4Data.recordWeights(d, xs[key[sample]]['xsec'])
        for cname, m in catMasks(d).items():
            table[cname][sample] = dict(yield100=float(w[m].sum()), n=int(m.sum()))
    for cname, rows in table.items():
        tot = sum(v['yield100'] for v in rows.values())
        rows['total'] = dict(yield100=tot, n=sum(v['n'] for v in rows.values()),
                             purity=rows['signal']['yield100'] / tot)
        print(cname, '%.0f' % tot, 'purity %.3f' % rows['total']['purity'], 'signal n', rows['signal']['n'])
    write('yields', dict(meta=provenance(stitch=info, weights='genWeight x pileup x muon SF x sigma L / sumw; no '
                                         'electron or b-tag SFs', lumi_fb=wp4Data.LUMI), table=table,
                         round4=dict(T=(20237, 0.76, 4551), W=(369080, 0.57, 61227), R_AK8=(433480, 0.43, 51870))))


def correlation(x, y, w):
    ok = np.isfinite(x) & np.isfinite(y)
    x, y, w = x[ok], y[ok], w[ok]
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    return float(np.average((x - mx) * (y - my), weights=w) /
                 np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)))


def unitVector(c, phi):
    s = np.sqrt(np.clip(1 - c * c, 0, None))
    return np.stack([s * np.cos(phi), s * np.sin(phi), c])


def resolution(r):
    """Core mean and width (ttreco.coreGauss) and the fraction beyond 3 core widths of the residuals r."""
    from bvana import ttreco
    r = r[np.isfinite(r)]
    m, s = ttreco.coreGauss(r)
    return dict(mean=float(m), sigma=float(s), tail3=float(np.mean(np.abs(r - m) > 3 * s)), n=int(len(r)))


def cardB(args):
    from bvana import neutrino, samples, spin, ttreco
    t, info, c = ttWithCats()
    phi = c['lep_phi']
    # record columns of the cache rows: the true b jets among the b candidates, the production's leptonic angles
    recCols = ('run', 'lumi', 'event', 'ak4_pt', 'ak4_eta', 'ak4_phi', 'ak4_b', 'ak4_dRbLep', 'ak4_dRbHad', 'lep_eta',
               'lep_phi', 'r4_jet_eta', 'r4_jet_phi', 'Wl_cosTheta', 'gen_Wl_cosTheta')
    nTT = int(np.sum(t['sample'][c['row']] == 0))
    parts = []
    for smp, sl in ((wp4Data.TT, slice(0, nTT)), (wp4Data.SLICE, slice(nTT, None))):
        rec = wp4Data.loadRecords(smp, lambda k: k in recCols)
        ir = samples.joinRows(rec, {k: c[k][sl] for k in ('file', 'run', 'lumi', 'event')})
        parts.append({k: rec[k][ir] for k in recCols})
    recC = {k: np.concatenate([p[k] for p in parts]) for k in recCols}
    eta4, phi4 = recC['ak4_eta'], recC['ak4_phi']
    dR4 = lambda e, p: np.hypot(eta4 - e[:, None], (phi4 - p[:, None] + np.pi) % (2 * np.pi) - np.pi)
    with np.errstate(invalid='ignore'):
        cand = (recC['ak4_pt'] > 30) & (dR4(recC['lep_eta'], recC['lep_phi']) > 0.4)
        outside = cand & ~(dR4(recC['r4_jet_eta'], recC['r4_jet_phi']) < 0.8)
        tagged = recC['ak4_b'] > 0.1272
        trueBTagged = {k: np.any(outside & tagged & (recC['ak4_dRb' + k] < 0.4), axis=1) for k in ('Lep', 'Had')}
        trueBTaggedR = {k: np.any(cand & tagged & (recC['ak4_dRb' + k] < 0.4), axis=1) for k in ('Lep', 'Had')}
    T = {k: v[c['row']] for k, v in t.items()}
    w = T['w']
    emu = np.isin(T['lepFlav'], (11, 13))
    lep = ttreco.p4PtEtaPhiM(c['lep_pt'], c['lep_eta'], phi, np.zeros(len(phi))).T
    mx, my = c['met_pt'] * np.cos(c['met_phi']), c['met_pt'] * np.sin(c['met_phi'])
    pz1, pz2, _ = neutrino.solutions(lep, mx, my)
    other = np.where(np.isclose(c['nu_pz'], pz1, rtol=0, atol=1e-6 * (1 + np.abs(pz1))), pz2, pz1)
    out = dict(meta=provenance(stitch=info, sample='e/mu tt l+jets candidates'), categories={})
    for cname, m in catMasks(c).items():
        if cname == 'R1b_AK8':
            continue
        m = m & emu & np.isfinite(c['chi2'])
        e = {}
        e['n'] = int(m.sum())
        e['complexFraction'] = float(np.average(c['complex'][m], weights=w[m]))
        real = m & ~c['complex']
        e['chosenRootCloser'] = float(np.average(np.abs(c['nu_pz'][real] - T['nu_pz'][real]) <
                                                 np.abs(other[real] - T['nu_pz'][real]), weights=w[real]))
        e['smallerRootCloser'] = float(np.average(
            np.abs(np.where(np.abs(pz1) < np.abs(pz2), pz1, pz2)[real] - T['nu_pz'][real]) <
            np.abs(np.where(np.abs(pz1) < np.abs(pz2), pz2, pz1)[real] - T['nu_pz'][real]), weights=w[real]))
        e['bLepCorrect'] = float(np.average(c['bLepOK'][m], weights=w[m]))
        tb = trueBTaggedR if cname.startswith('R') else trueBTagged
        e['bLepTaggedCandidate'] = float(np.average(tb['Lep'][m], weights=w[m]))
        e['bLepCorrectGivenTagged'] = float(np.average(c['bLepOK'][m & tb['Lep']], weights=w[m & tb['Lep']]))
        if cname != 'T':
            e['bothBCorrect'] = float(np.average(c['bLepOK'][m] & c['bHadOK'][m], weights=w[m]))
            both = m & tb['Lep'] & tb['Had']
            e['bothBTaggedCandidates'] = float(np.average(both[m], weights=w[m]))
            e['bothBCorrectGivenTagged'] = float(np.average(c['bLepOK'][both] & c['bHadOK'][both], weights=w[both]))
        if cname.startswith('R'):
            e['fullCorrect'] = float(np.average(c['bLepOK'][m] & c['bHadOK'][m] & c['correct'][m], weights=w[m]))
        e['correctCandidate'] = float(np.average(c['correct'][m], weights=w[m]))
        with np.errstate(invalid='ignore', divide='ignore'):
            e['mtt'] = resolution(c['mtt'][m] / T['mtt'][m] - 1)
            e['WhPt'] = resolution(c['Wh_pt'][m] / T['Wh_pt'][m] - 1)
            e['WhY'] = resolution(c['Wh_y'][m] - T['Wh_y'][m])
        for wk in ('l', 'h'):
            for frame in ('lab', 'top'):
                rc, tc = c['%s_%s_c' % (wk, frame)][m], T['%s_%s_c' % (wk, frame)][m]
                if not np.isfinite(rc).any():
                    continue
                if wk == 'h':
                    e['corr_h_%s_absc' % frame] = correlation(np.abs(rc), np.abs(tc), w[m])
                else:
                    e['corr_l_%s_c' % frame] = correlation(rc, tc, w[m])
                    dphi = np.angle(np.exp(1j * (c['l_%s_phi' % frame][m] - T['l_%s_phi' % frame][m])))
                    e['l_%s_phi_resolution' % frame] = resolution(dphi)
        for wk in ('h', 'l'):
            rq, tq = c['q%s_c' % wk][m], T['q%s_c' % wk][m]
            if not np.isfinite(rq).any():
                continue
            cosA = np.sum(unitVector(rq, c['q%s_phi' % wk][m]) * unitVector(tq, T['q%s_phi' % wk][m]), axis=0)
            ang = np.arccos(np.clip(cosA, -1, 1))
            ok = np.isfinite(ang)
            e['q%s_angle_median' % wk] = float(np.median(ang[ok]))
            e['q%s_angle_q68' % wk] = float(np.quantile(ang[ok], 0.68))
        e['usableA'] = bool(e.get('corr_l_top_c', 0) >= 0.6)
        # the leptonic lab angle against the LHE truth with the production's W-mass neutrino, and level (ii) against (i)
        e['corr_l_lab_c_productionNu'] = correlation(recC['Wl_cosTheta'][m], T['l_lab_c'][m], w[m])
        e['corr_l_lab_c_productionNu_vsLevel2'] = correlation(recC['Wl_cosTheta'][m], recC['gen_Wl_cosTheta'][m], w[m])
        e['corr_l_lab_c_level2_vsLevel1'] = correlation(recC['gen_Wl_cosTheta'][m], T['l_lab_c'][m], w[m])
        out['categories'][cname] = e
        print(cname, {k: v for k, v in e.items() if not isinstance(v, dict)})
    write('cardB', out)


def migrationSet(cname):
    if cname.startswith('R'):
        return {'pt': np.array([0, 100, 200, 300, 450.]), 'absy': np.array([0, 0.8, 1.6, 2.4]),
                'mtt': np.array([0, 400, 500, 700, 1e9])}
    return {'pt': np.array([200, 300, 450.]), 'absy': np.array([0, 0.8, 1.6, 2.4]), 'mtt': np.array([0, 600, 750, 1e9])}


def binIndex(x, edges):
    """Bin index of x in edges (-1 below the first edge or nan, len(edges) - 1 at or above the last)."""
    i = np.digitize(x, edges) - 1
    return np.where(np.isfinite(x), i, -1)


def migrations(args):
    from bvana import ttreco
    t, info, c = ttWithCats()
    T = {k: v[c['row']] for k, v in t.items()}
    emu = np.isin(T['lepFlav'], (11, 13))
    half = (c['event'] % 2 == 0)
    out = dict(meta=provenance(stitch=info, sample='e/mu tt l+jets candidates; truth level i'), categories={})
    for cname, m in catMasks(c).items():
        if cname == 'R1b_AK8':
            continue
        m = m & emu & np.isfinite(c['chi2'])
        res = migrationResult(T, c, m, cname, half)
        out['categories'][cname] = res
        print(cname, {v: (np.round(x['purity'], 2).tolist(), np.round(x['stability'], 2).tolist(),
                          {k: round(x[k]['chi2'], 1) for k in x if k.startswith('closure')},
                          round(x['closure_nominal']['chi2Transposed'], 1))
                      for v, x in res.items()})
    write('migrations_v2', out)


def migrationResult(T, c, m, cname, half, fineBelow=False):
    """Card D for the candidates m of category cname: purity, stability, closure (half -> ~half), per variable; T the
    truth of the rows (with 'w'), c the cache rows. fineBelow: the m(tt) closure also with true columns split below
    700 GeV (card E3)."""
    from bvana import ttreco
    res = {}
    for var, edges in migrationSet(cname).items():
        nb = len(edges) - 1
        tv = {'pt': T['Wh_pt'], 'absy': np.abs(T['Wh_y']), 'mtt': T['mtt']}[var]
        rv = {'pt': c['Wh_pt'], 'absy': np.abs(c['Wh_y']), 'mtt': c['mtt']}[var]
        tb, rb = binIndex(tv, edges), binIndex(rv, edges)
        M, pur, stab = ttreco.migration(tb[m], rb[m], nb, T['w'][m])
        r = dict(edges=edges, M=M, purity=pur, stability=stab,
                 trueUnder=float(T['w'][m & (tb < 0)].sum()), trueOver=float(T['w'][m & (tb >= nb)].sum()))
        # the parts of the impurity: correct candidates only; candidates whose truth is inside the binned range
        r['purityCorrect'], r['stabilityCorrect'] = ttreco.migration(tb[m & c['correct']], rb[m & c['correct']], nb,
                                                                     T['w'][m & c['correct']])[1:]
        inR = m & (tb >= 0) & (tb < nb)
        r['purityTrueInRange'] = ttreco.migration(tb[inR], rb[inR], nb, T['w'][inR])[1]
        # closure: half A's response (under/overflow as extra true columns) predicts half B's reco yields
        A, B = m & half, m & ~half
        for tag, wt in (('nominal', T['w']), ('mttSlope', T['w'] * np.exp(-0.001 * (T['mtt'] - 500)))):
            cl = ttreco.migrationClosure(tb[A], rb[A], T['w'][A], tb[B], rb[B], wt[B], nb, nb)
            cl['chi2Transposed'] = ttreco.migrationClosure(tb[A], rb[A], T['w'][A], tb[B], rb[B], wt[B], nb, nb,
                                                           transpose=True)['chi2']
            r['closure_' + tag] = cl
        if var == 'mtt':
            # the response varies within the wide true bins: finer true columns above 700 GeV
            fine = np.concatenate([edges[edges < 700], [700.0, 850.0, 1000.0, 1e9]])
            ft = binIndex(tv, fine)
            for tag, wt in (('nominal', T['w']), ('mttSlope', T['w'] * np.exp(-0.001 * (T['mtt'] - 500)))):
                cl = ttreco.migrationClosure(ft[A], rb[A], T['w'][A], ft[B], rb[B], wt[B], len(fine) - 1, nb)
                r['closureFineTrue_' + tag] = dict(cl, trueEdges=fine)
            if fineBelow:
                fine2 = np.unique(np.concatenate([edges[edges < 400], [400.0, 450.0, 500.0, 600.0, 700.0, 850.0,
                                                                        1000.0, 1e9]]))
                ft = binIndex(tv, fine2)
                for tag, wt in (('nominal', T['w']), ('mttSlope', T['w'] * np.exp(-0.001 * (T['mtt'] - 500)))):
                    cl = ttreco.migrationClosure(ft[A], rb[A], T['w'][A], ft[B], rb[B], wt[B], len(fine2) - 1, nb)
                    r['closureFineTrueAll_' + tag] = dict(cl, trueEdges=fine2)
        res[var] = r
    return res


PROD = '/uscms_data/d3/srothman/vpolgen/scratch_claude/wp4b/prod4'
PROD_TESTS = [('W', 'pt200-300'), ('W', 'pt300-450'), ('W', 'pt200-450'), ('T', 'pt200-450'),
              ('R_AK8', 'pt100-200'), ('R_AK8', 'pt200-300'), ('R_AK8', 'pt300-450')]
C_CELLS, PHI_CELLS = np.linspace(-1, 1, 21), np.linspace(-np.pi, np.pi, 13)


def cellOf(c, phi):
    ic = np.clip(np.digitize(c, C_CELLS) - 1, 0, 19)
    ip = np.clip(np.digitize(phi, PHI_CELLS) - 1, 0, 11)
    return ic * 12 + ip


def witnessCells(t, m, frame, ih, il):
    """(lam, omegaCell (240, 240), omega10 (10, 10), withinCell) for the bin's events m: the witness c of the truth
    Theta of all of them in `frame` (hadronic W first, its rank-1 parameters dropped), the cell means of the
    single-event witness omega = sum_ab c_ab f_a(h) f_b(l) built from the per-W cell means of the dual functions (all
    events, unweighted; the 10 x 10 table in cos theta likewise), and the fraction of the events' Var(omega) within the
    240 x 240 cells. Not detected (lam > -tol): lam and None."""
    from bvana import joint, ttspin
    fH, fL = (joint.dualFunctions(*angles(t, wk, frame, m), 1.0) for wk in ('h', 'l'))
    th, _ = joint.truthTheta(fH, fL, t['w'][m])
    lam, c = ttspin.witness(th[None], ttspin.measurable(np.zeros(1, bool), np.ones(1, bool)))
    if not lam[0] < 0:
        return float(lam[0]), None, None, None
    cellMean = lambda f, i, n: np.stack([np.bincount(i, fa, minlength=n) for fa in f]) / np.maximum(np.bincount(i, minlength=n), 1)
    F, G = cellMean(fH, ih, 240), cellMean(fL, il, 240)
    omegaCell = np.einsum('ab,ai,bj->ij', c[0], F, G)
    e10 = np.linspace(-1, 1, 11)
    i10 = [np.clip(np.digitize(t['%s_%s_c' % (wk, frame)][m], e10) - 1, 0, 9) for wk in ('h', 'l')]
    omega10 = np.einsum('ab,ai,bj->ij', c[0], cellMean(fH, i10[0], 10), cellMean(fL, i10[1], 10))
    wev = np.einsum('ab,an,bn->n', c[0], fH, fL)
    within = float(np.var(wev - omegaCell[ih, il]) / np.var(wev))
    return float(lam[0]), omegaCell, omega10, within


def prodprep(args):
    from bvana import spin, ttreco
    os.makedirs(PROD, exist_ok=True)
    t, info, _ = ttWithCats()
    # e/mu signal of the inclusive sample only: the tested counts are unweighted, and the slice would over-represent
    # m(tt) 700-1000 GeV
    keepRows = np.isin(t['lepFlav'], (11, 13)) & (t['sample'] == 0)
    t = {k: v[keepRows] for k, v in t.items()}
    sels = selections(t)
    rng = np.random.default_rng(7)
    # per lepton charge: the odd marginals of each W flip with the charge, so the charge-summed efficiency is a mixture
    # of two products and fails the test without any interaction
    tests = [(c, b, f, q) for c, b in PROD_TESTS for f in ('lab', 'top') for q in CHARGES]
    alpha = 0.01 / len(tests)
    prep = dict(meta=provenance(stitch=info, sample='inclusive TTtoLNu2Q only, e/mu at the LHE'), alpha=alpha, tests={})
    jobs = []
    for cname, bname, frame, q in tests:
        cut = dict(bins(cname))[bname]
        m = inBin(t, cut) & chargeMask(t, q)
        sel = sels[cname][m]
        name = '%s_%s_%s_%s' % (cname, bname, frame, q)
        ch, ph = t['h_%s_c' % frame][m], t['h_%s_phi' % frame][m]
        cl, pl = t['l_%s_c' % frame][m], t['l_%s_phi' % frame][m]
        ih, il = cellOf(ch, ph), cellOf(cl, pl)
        N = np.bincount(ih * 240 + il, minlength=240 * 240).reshape(240, 240).astype(float)
        K = np.bincount((ih * 240 + il)[sel], minlength=240 * 240).reshape(240, 240).astype(float)
        e10 = np.linspace(-1, 1, 11)
        N10 = np.histogram2d(ch, cl, [e10, e10])[0]
        K10 = np.histogram2d(ch[sel], cl[sel], [e10, e10])[0]
        lam, omegaCell, omega10, within = witnessCells(t, m, frame, ih, il)
        cc = np.repeat(0.5 * (C_CELLS[1:] + C_CELLS[:-1]), 12)
        out = os.path.join(PROD, name + '.npz')
        if os.path.exists(out):
            raise FileExistsError(out)
        extra = {} if omegaCell is None else dict(omegaCell=omegaCell, omega10=omega10)
        np.savez(out, N=N, K=K, N10=N10, K10=K10, cH=cc, cL=cc, c10=0.5 * (e10[1:] + e10[:-1]), alpha=np.array(alpha),
                 **extra)
        # log-link gamma summary (unselected events subsampled)
        n = len(sel)
        f = min(1.0, 1e6 / max((~sel).sum(), 1))
        keepEv = sel | (rng.uniform(size=n) < f)
        wl = np.where(sel, 1.0, 1 / f)[keepEv]
        Yh = spin.testFunctions(*angles(t, 'h', frame, m))[1:][:, keepEv]
        Yl = spin.testFunctions(*angles(t, 'l', frame, m))[1:][:, keepEv]
        g, ge, _ = ttreco.logLinkFit(Yh, Yl, sel[keepEv], wl)
        prep['tests'][name] = dict(category=cname, bin=bname, frame=frame, charge=q, nAll=int(n), nSel=int(sel.sum()),
                                   cellsOccupied=int((N > 0).sum()), witnessLambda=lam, withinCellVarFraction=within,
                                   gamma=g, gammaSigma=ge, gammaMaxPull=float(np.max(np.abs(g / ge))),
                                   gammaCC=float(g[0, 0]), gammaCCSigma=float(ge[0, 0]), subsample=f)
        jobs.append('%s wp4Results.py prodtest IN/%s.npz OUT/%s.json' % (name, name, name))
        print(name, {k: v for k, v in prep['tests'][name].items() if k not in ('gamma', 'gammaSigma')}, flush=True)
    import json
    with open(os.path.join(PROD, 'prep.json'), 'w') as fo:
        json.dump(prep, fo, indent=1, default=lambda x: x.tolist() if isinstance(x, np.ndarray) else float(x))
    with open(args.extra[0], 'w') as fo:
        fo.write('\n'.join(jobs) + '\n')


def productPower(N, K, omega, nullD, alpha, nToys, full, rng, thin):
    """The witness plant of a test (ttreco.witnessPlant on the binomial product fit) and the test's power against it:
    the shift after the refit, the planted defects (the plant without the additive projection; its additive part
    alone), the noncentrality of the plant and of c_h c_l-like alternatives at the same shift, the power predicted
    from the noncentrality (the scaled-chi2 null of nullD shifted by it), and the rejection rate over nToys toys drawn
    from the planted model. full: each toy gets its own conditional null (50 samples); else the toys are compared
    with nullD, which holds only where the margins barely move (checked on 3 toys with their own null)."""
    from scipy.stats import chi2
    from bvana import ttreco
    Pb = ttreco.productFit(N, K)
    delta, kappa, h = ttreco.witnessPlant(N, Pb, omega)
    shift, Pr = ttreco.selectedShift(N, Pb, delta, omega)
    Pd = np.clip(Pb * (1 + delta), 0, 1)
    lam = ttreco.deviance(N, N * Pd, Pr)
    S = N * Pb
    g = omega - np.sum(S * omega) / S.sum()
    kg = 0.01 / (np.sum(S * g * omega) / S.sum())
    noProj = ttreco.selectedShift(N, Pb, kg * g, omega)[0]
    add = kg * (g - ttreco.additiveResidual(g, np.where(Pb < 1, S / np.clip(1 - Pb, 1e-12, None), 0)))
    addShift = ttreco.selectedShift(N, Pb, add, omega)[0]

    def scaledLam(d):
        s, Q = ttreco.selectedShift(N, Pb, d, omega)
        return float(ttreco.deviance(N, N * np.clip(Pb * (1 + d), 0, 1), Q) * (0.01 / s) ** 2)
    I = N.shape[0]
    cc = np.repeat(np.linspace(-0.95, 0.95, 20), I // 20) if I == 240 else np.linspace(-0.9, 0.9, I)
    alt = {'c_h c_l': scaledLam(0.05 * np.outer(cc, cc)), 'c_h^2 c_l': scaledLam(0.05 * np.outer(cc ** 2 - 1 / 3, cc)),
           'c_h c_l^2': scaledLam(0.05 * np.outer(cc, cc ** 2 - 1 / 3))}
    m, v = nullD.mean(), nullD.var(ddof=1)
    Dcrit = chi2.isf(alpha, 2 * m * m / v) * v / (2 * m)
    predicted = float(chi2.sf((Dcrit - lam) * 2 * m / v, 2 * m * m / v))
    Ni = N.astype(int)
    toys = [rng.binomial(Ni, Pd).astype(float) for _ in range(nToys)]
    if full:
        rs = [ttreco.conditionalProductTest(N, Kt, 50, thin, 5 * thin, rng) for Kt in toys]
        Dt, pt = np.array([r['D'] for r in rs]), np.array([r['pTail'] for r in rs])
        check = []
    else:
        Dt = np.array([ttreco.deviance(N, Kt, ttreco.marginFit(N, Kt)) for Kt in toys])
        pt = np.array([ttreco.tailP(d, nullD) for d in Dt])
        check = [dict(pShortcut=float(q), pTail=float(ttreco.conditionalProductTest(N, Kt, 50, thin, 5 * thin, rng)['pTail']))
                 for Kt, q in zip(toys[:3], pt)]
    return dict(kappa=float(kappa), maxAbsDelta=float(np.abs(delta).max()), shiftAfterRefit=float(shift),
                noncentrality=float(lam), shiftNoProjection=float(noProj), shiftAdditivePart=float(addShift),
                noncentralityAlternatives=alt, powerPredicted=predicted, toyD=Dt.tolist(), toyPTail=pt.tolist(),
                fullToys=bool(full), power=float(np.mean(pt < alpha)), powerAt001=float(np.mean(pt < 0.01)),
                shortcutCheck=check)


def prodtest(args):
    import json
    from bvana import ttreco
    z = np.load(args.extra[0])
    rng = np.random.default_rng(11)
    alpha = float(z['alpha'])
    res = {}
    # 240 x 240: the conditional null moves with the margins, so each toy gets its own (review of the shortcut on
    # R_AK8 300-450: toys' p 0.47-0.93 with their own null, 1.0 against the observed table's)
    for tag, N, K, om, thin, nToys, full in (('cells240', z['N'], z['K'], 'omegaCell', 40, 10, True),
                                             ('proj10', z['N10'], z['K10'], 'omega10', 10, 40, False)):
        r = ttreco.conditionalProductTest(N, K, 200, thin, 5 * thin, rng)
        pCal = r['pTail'] if r['p'] <= 1 / 201 else r['p']
        res[tag] = dict(D=float(r['D']), p=float(r['p']), pTail=float(r['pTail']), pCalibrated=float(pCal),
                        nullMean=float(r['nullD'].mean()), nullSd=float(r['nullD'].std(ddof=1)),
                        accept=float(r['accept']), rejects=bool(pCal < alpha))
        if om in z.files:
            res[tag]['plant'] = productPower(N, K, z[om], r['nullD'], alpha, nToys, full, rng, thin)
        print(tag, {k: v for k, v in res[tag].items() if k != 'plant'},
              {k: v for k, v in res[tag].get('plant', {}).items() if k not in ('toyD', 'toyPTail')}, flush=True)
    with open(args.extra[1], 'w') as fo:
        json.dump(dict(alpha=alpha, **res), fo, indent=1)


def prodsize(args):
    """Size of the conditional product test at a pilot table's occupancy: truth = the binomial product fitted to the
    table (an exact product), nRep replicas K ~ Binomial(N, P*) each tested (100 null samples); the planted defect is
    the parametric bootstrap from each replica's own fit (40 replicas, the calibration before review item 1), on
    nDefect replicas. Arguments: in.npz out.json nRep nDefect seed."""
    import json
    from bvana import ttreco
    z = np.load(args.extra[0])
    nRep, nDef, seed = (int(x) for x in args.extra[2:5])
    rng = np.random.default_rng(seed)
    N = z['N'].astype(float)
    Ps = ttreco.productFit(N, z['K'].astype(float))
    Ni = N.astype(int)
    cond = []
    for _ in range(nRep):
        r = ttreco.conditionalProductTest(N, rng.binomial(Ni, Ps).astype(float), 100, 40, 200, rng)
        cond.append(dict(p=float(r['p']), pTail=float(r['pTail']), z=float((r['D'] - r['nullD'].mean()) / r['nullD'].std(ddof=1))))
    boot = []
    for _ in range(nDef):
        K = rng.binomial(Ni, Ps).astype(float)
        P = ttreco.productFit(N, K)
        D = ttreco.deviance(N, K, P)
        Db = np.array([ttreco.deviance(N, Kb, ttreco.productFit(N, Kb)) for Kb in
                       (rng.binomial(Ni, P).astype(float) for _ in range(40))])
        boot.append(dict(pTail=float(ttreco.tailP(D, Db)), z=float((D - Db.mean()) / Db.std(ddof=1))))
    with open(args.extra[1], 'w') as fo:
        json.dump(dict(conditional=cond, plantedBootstrap=boot), fo, indent=1)
    print('conditional p<0.05 %.2f, defect pTail<0.05 %.2f' % (np.mean([c['p'] < 0.05 for c in cond]),
                                                              np.mean([b['pTail'] < 0.05 for b in boot] or [np.nan])))


def prodcollect(args):
    """Routes (card A, revision 2026-12-17): the set of calibrated p-values must be uniform (KS p > 0.01) with none
    below 0.01 / n; then per test 'product' if neither table rejects and the 240 x 240 test's power at a realisable
    plant (no clipping, shift 0.01 within 5%) is >= 0.8, else 'underpowered' or
    'rejects factorisation'; 'not applicable' where the bin's truth state is not detected (no witness)."""
    import glob
    import json
    import tarfile
    from scipy.stats import kstest
    prep = json.load(open(os.path.join(PROD, 'prep.json')))
    tests = {}
    for name, p in prep['tests'].items():
        with tarfile.open(os.path.join(args.extra[0], name + '.tar')) as tf:
            r = json.load(tf.extractfile('./%s.json' % name))
        tests[name] = dict(p, **r)
    n = len(tests)
    out = dict(meta=dict(prep['meta'], collected=args.extra[0]), alpha=prep['alpha'], tests=tests, nTests=n)
    for tag in ('cells240', 'proj10'):
        pc = np.array([v[tag]['pCalibrated'] for v in tests.values()])
        out['set_' + tag] = dict(ks=float(kstest(pc, 'uniform').pvalue), nBelowAlpha=int(np.sum(pc < 0.01 / n)),
                                 nBelow005=int(np.sum(pc < 0.05)))
    size = {}
    for tar in sorted(glob.glob(os.path.join(args.extra[0], 'size_*.tar'))):
        job = os.path.basename(tar)[:-4]
        with tarfile.open(tar) as tf:
            r = json.load(tf.extractfile('./%s.json' % job))
        d = size.setdefault(job[5:job.rindex('_')], dict(conditional=[], plantedBootstrap=[]))
        for k in d:
            d[k] += r[k]
    for name, d in size.items():
        p = np.array([x['p'] for x in d['conditional']])
        pb = np.array([x['pTail'] for x in d['plantedBootstrap']])
        size[name] = dict(n=len(p), below005=float(np.mean(p < 0.05)), below001=float(np.mean(p < 0.01)),
                          ks=float(kstest(p, 'uniform').pvalue), zMean=float(np.mean([x['z'] for x in d['conditional']])),
                          defectN=len(pb), defectBelow005=float(np.mean(pb < 0.05)),
                          defectZMean=float(np.mean([x['z'] for x in d['plantedBootstrap']])))
    out['size'] = size
    print('size', size)
    setOk = all(out['set_' + t]['ks'] > 0.01 and out['set_' + t]['nBelowAlpha'] == 0 for t in ('cells240', 'proj10'))
    out['setConsistentWithFactorisation'] = bool(setOk)
    for name, v in tests.items():
        a, b = v['cells240'], v['proj10']
        for t in (a, b):
            if 'plant' in t:
                # a plant is realisable only without clipping (|delta| < 1) and when it moves the witness by 0.01
                t['plant']['valid'] = bool(t['plant']['maxAbsDelta'] < 1 and abs(t['plant']['shiftAfterRefit'] / 0.01 - 1) < 0.05)
        if 'plant' not in a:
            v['route'] = 'not applicable (truth state not detected: no witness)'
        elif a['rejects'] or b['rejects'] or not setOk:
            v['route'] = 'rejects factorisation' if (a['rejects'] or b['rejects']) else 'set not consistent with factorisation'
        else:
            v['route'] = 'product' if a['plant']['valid'] and a['plant']['power'] >= 0.8 else 'underpowered'
        print(name, v['route'], {x: round(a[x], 4) for x in ('D', 'nullMean', 'pCalibrated')},
              {x: round(a['plant'][x], 4) for x in ('kappa', 'shiftAfterRefit', 'power', 'powerPredicted', 'noncentrality')}
              if 'plant' in a else '')
    print({k: v for k, v in out.items() if k.startswith('set')})
    write('product_v2', out)


def cardA(args):
    from bvana import spin, ttreco
    t, info, _ = ttWithCats()
    sig = (t['lepFlav'] == 11) | (t['lepFlav'] == 13)
    t = {k: v[sig] for k, v in t.items()}
    group = (t['event'] % 20).astype(int)
    sels = selections(t)
    out = dict(meta=provenance(stitch=info, signal='e/mu tt l+jets at the LHE'), shifts={}, lmax={}, edge={},
               azimuth={})
    arrays = {}
    # l = 3, 4 moments of the truth angles (all events of each bin), and the planted fold c -> |c|
    for cname in ('W', 'R_AK8'):
        for bname, cut in bins(cname):
            m = inBin(t, cut)
            for w in ('h', 'l'):
                for frame in ('lab', 'top'):
                    th, ph = angles(t, w, frame, m)
                    res = {}
                    for tag, (a, b) in (('nominal', (th, ph)),
                                        ('plantedFold', (np.arccos(np.abs(np.cos(th))), ph + np.pi * (np.cos(th) < 0)))):
                        mean, cov = spin.higherMoments(a, b, t['w'][m])
                        res[tag] = dict(chi2=float(mean @ np.linalg.solve(cov, mean)), ndf=16,
                                        maxPull=float(np.max(np.abs(mean) / np.sqrt(np.diag(cov)))))
                    out['lmax']['%s/%s/%s' % (bname, w, frame)] = res
    # selection shifts and efficiencies
    for cname, sel in sels.items():
        for (bname, cut), q in itertools.product(bins(cname), ('all',) + CHARGES):
            m = inBin(t, cut) & chargeMask(t, q)
            s = sel[m]
            entry = dict(eff=float(t['w'][m][s].sum() / t['w'][m].sum()), nSel=int(s.sum()), nAll=int(m.sum()),
                         kishSel=kish(t['w'][m][s]), kishAll=kish(t['w'][m]))
            for w in ('h', 'l'):
                for frame in ('lab', 'top'):
                    th, ph = angles(t, w, frame, m)
                    d, e = ttreco.momentShift(th, ph, s, t['w'][m], groups=group[m])
                    entry['%s_%s' % (w, frame)] = dict(delta=d, sigma=e)
            if cname == 'W':
                th, ph = angles(t, 'h', 'lab', m)
                cont = ttreco.contained(th, ph, 80.4, t['Wh_pt'][m], t['Wh_eta'][m], t['Wh_phi'][m])
                d, e = ttreco.momentShift(th, ph, cont, t['w'][m], groups=group[m])
                entry['h_lab_containedOnly'] = dict(delta=d, sigma=e, eff=float(t['w'][m][cont].sum() / t['w'][m].sum()))
            out['shifts']['%s/%s/%s' % (cname, bname, q)] = entry
            if bname in ('pt200-450', 'pt0-450') and q == 'all':
                for w in ('h', 'l'):
                    for frame in ('lab', 'top'):
                        c, ph = t['%s_%s_c' % (w, frame)][m], t['%s_%s_phi' % (w, frame)][m]
                        e2 = [np.linspace(-1, 1, 21), np.linspace(-np.pi, np.pi, 13)]
                        arrays['map_%s_%s_%s_%s_all' % (cname, bname, w, frame)] = np.histogram2d(c, ph, e2, weights=t['w'][m])[0]
                        arrays['map_%s_%s_%s_%s_sel' % (cname, bname, w, frame)] = np.histogram2d(c[s], ph[s], e2, weights=t['w'][m][s])[0]
    # edge half-heights of the W category (lab frame, phi-averaged eps(|cos theta*|))
    W = sels['W']
    ce = np.linspace(0, 1, 41)
    cc = 0.5 * (ce[1:] + ce[:-1])
    for lo in range(200, 300, 20):
        for ylo, yhi in ((0, 0.5), (0.5, 1.0), (1.0, 1.5), (1.5, 2.0), (2.0, 2.4)):
            m = (t['Wh_pt'] >= lo) & (t['Wh_pt'] < lo + 20) & (np.abs(t['Wh_y']) >= ylo) & (np.abs(t['Wh_y']) < yhi)
            ptc, yc = lo + 10.0, 0.5 * (ylo + yhi)
            eta = np.arcsinh(np.sqrt(80.4 ** 2 + ptc ** 2) * np.sinh(yc) / ptc)
            cg, pg = np.meshgrid(np.linspace(0, 1, 2001), np.linspace(-np.pi, np.pi, 73))
            ok = ttreco.contained(np.arccos(cg.ravel()), pg.ravel(), 80.4, ptc, eta, 0.0).reshape(cg.shape)
            band = (float(cg[~ok].min()), float(cg[ok].max()))
            res = dict(band=band, n=int(m.sum()), nSel=int((m & W).sum()))
            for tag, key in (('nominal', 'h_lab_c'), ('plantedLeptonic', 'l_lab_c')):
                ac = np.abs(t[key][m])
                num = np.histogram(ac[W[m]], ce, weights=t['w'][m][W[m]])[0]
                den = np.histogram(ac, ce, weights=t['w'][m])[0]
                eps = num / np.where(den > 0, den, np.nan)
                plateau = np.nanmean(eps[cc < 0.3])
                below = np.flatnonzero((eps < plateau / 2) & (cc > 0.3))
                half = np.nan
                if len(below):
                    i = below[0]
                    half = float(np.interp(plateau / 2, [eps[i], eps[i - 1]], [cc[i], cc[i - 1]]))
                res[tag] = dict(halfHeight=half, plateau=float(plateau),
                                inBand=bool(band[0] - 0.03 <= half <= band[1] + 0.03), eps=eps)
            out['edge']['pt%d-%d_absy%g-%g' % (lo, lo + 20, ylo, yhi)] = res
    # azimuth amplitudes of the W category (80 cells of the Herwig study; hard-process lab angles)
    import azimuthTests as az
    import recoilMaps as rm
    m = (t['Wh_pt'] >= 200) & (t['Wh_pt'] < 450) & (np.abs(t['Wh_eta']) < 2.4)
    for tag, phiShift in (('nominal', 0.0), ('plantedXAway', np.pi)):
        for edges, ename in ((az.ETA_EDGES, 'fine'), (az.ETA_EDGES_COARSE, 'coarse')):
            cells, nC = az.cellsOf(t['Wh_pt'][m], np.abs(t['Wh_eta'][m]), t['h_lab_c'][m], edges)
            phi = np.angle(np.exp(1j * (t['h_lab_phi'][m] + phiShift)))
            r = rm.azimuthEfficiency(cells, phi, W[m], nC)
            out['azimuth']['%s_%s' % (tag, ename)] = az.amplitudes(r)
    write('cardA_v2', out, arrays)


def diagnostics(args):
    """Diagnostics quoted with card A's and card B's surprises (planning/wp4.md; review items 5, 6, 8): the azimuth
    amplitudes a1, a2 of the W category and its parts (hard-process containment alone, correct and wrong candidates);
    the W and R_AK8 leptonic efficiency against the charged lepton's lab cos theta per charge (200-300 GeV), its
    half-height and the efficiencies above 0.5 / below -0.5 of the fermion's cos theta; the p_T(W_had) core bias of
    correct candidates per slice of the true p_T; and the split of the W category's offset (TTtoLNu2Q only) into
    gen AK8 jet / LHE W, reco / gen AK8 jet and GenHadV / LHE W."""
    import azimuthTests as az
    import recoilMaps as rm
    from bvana import samples, ttreco
    t, info, c = ttWithCats()
    sig = np.isin(t['lepFlav'], (11, 13))
    sels = selections(t)
    out = dict(meta=provenance(stitch=info, sample='e/mu tt l+jets at the LHE'), azimuth={}, leptonicEdge={},
               ptBias={}, ptOffsetSplit={})
    corr = np.zeros(len(t['w']), bool)
    corr[c['row']] = c['correct']
    m = sig & (t['Wh_pt'] >= 200) & (t['Wh_pt'] < 450) & (np.abs(t['Wh_eta']) < 2.4)
    cont = np.zeros(len(t['w']), bool)
    cont[m] = ttreco.contained(np.arccos(np.clip(t['h_lab_c'][m], -1, 1)), t['h_lab_phi'][m], 80.4, t['Wh_pt'][m],
                               t['Wh_eta'][m], t['Wh_phi'][m])
    W = sels['W']
    cells, nC = az.cellsOf(t['Wh_pt'][m], np.abs(t['Wh_eta'][m]), t['h_lab_c'][m], az.ETA_EDGES)
    for name, s in (('containedOnly', cont), ('W', W), ('W_correct', W & corr), ('W_wrong', W & ~corr),
                    ('W_and_contained', W & cont)):
        r = az.amplitudes(rm.azimuthEfficiency(cells, t['h_lab_phi'][m], s[m], nC))
        out['azimuth'][name] = dict(a1=r['relative'][0], a1Sigma=r['relativeSigma'][0], a2=r['relative'][2],
                                    a2Sigma=r['relativeSigma'][2], nSel=int(s[m].sum()))
    e = np.linspace(-1, 1, 41)
    cc = 0.5 * (e[1:] + e[:-1])
    for cname in ('W', 'R_AK8'):
        b = inBin(t, dict(bins(cname))['pt200-300']) & sig
        for q in CHARGES:
            mm = b & chargeMask(t, q)
            cf = t['l_lab_c'][mm]
            cl = cf * (1 if q == 'lepMinus' else -1)
            s = sels[cname][mm]
            w = t['w'][mm]
            num, den = np.histogram(cl[s], e, weights=w[s])[0], np.histogram(cl, e, weights=w)[0]
            eps = num / den / (num.sum() / den.sum())
            plateau = float(np.mean(eps[cc > 0]))
            i = int(np.flatnonzero(eps >= plateau / 2)[0])
            half = float(np.interp(plateau / 2, [eps[i - 1], eps[i]], [cc[i - 1], cc[i]])) if i > 0 else float(cc[0])
            out['leptonicEdge']['%s/%s' % (cname, q)] = dict(
                epsOverMean=eps, halfHeight=half, plateau=plateau,
                effFermionAbove05=float(w[s & (cf > 0.5)].sum() / w[cf > 0.5].sum()),
                effFermionBelowM05=float(w[s & (cf < -0.5)].sum() / w[cf < -0.5].sum()))
    T = {k: v[c['row']] for k, v in t.items()}
    emu = np.isin(T['lepFlav'], (11, 13))
    for cname, code in (('W', 2), ('T', 1), ('R_AK8', 3)):
        mc = (c['cat'] == code) & emu & np.isfinite(c['chi2']) & c['correct']
        if cname == 'R_AK8':
            mc &= c['r4_has']
        for lo, hi in ((100, 200), (200, 230), (230, 260), (260, 300), (300, 450), (450, 800)):
            k = mc & (T['Wh_pt'] >= lo) & (T['Wh_pt'] < hi)
            if k.sum() < 200:
                continue
            mu, sd = ttreco.coreGauss(c['Wh_pt'][k] / T['Wh_pt'][k] - 1)
            out['ptBias']['%s/%d-%d' % (cname, lo, hi)] = dict(n=int(k.sum()), coreMean=float(mu), coreSigma=float(sd))
    C = loadCats(wp4Data.TT)
    rec = wp4Data.loadRecords(wp4Data.TT, lambda k: k in ('run', 'lumi', 'event', 'V_pt', 'V_found', 'gak8_pt',
                                                           'gak8_eta', 'gak8_phi'))
    ir = samples.joinRows(rec, C)
    tr = wp4Data.loadTruth(wp4Data.TT, lambda k: k in ('Wh_pt', 'lepFlav'))
    it = samples.joinRows(tr, C)
    mW = (C['cat'] == 2) & np.isfinite(C['chi2']) & C['correct'] & np.isin(tr['lepFlav'][it], (11, 13)) & \
        rec['V_found'][ir].astype(bool)
    reco, lhe, v = C['r4_jet_pt'], tr['Wh_pt'][it], rec['V_pt'][ir]
    ge, gp = rec['gak8_eta'][ir], rec['gak8_phi'][ir]
    dR = np.nan_to_num(np.hypot(ge - C['r4_jet_eta'][:, None],
                                (gp - C['r4_jet_phi'][:, None] + np.pi) % (2 * np.pi) - np.pi), nan=9)
    k = np.argmin(dR, axis=1)
    gpt = np.where(dR.min(axis=1) < 0.4, rec['gak8_pt'][ir][np.arange(len(k)), k], np.nan)
    for lo, hi in ((200, 230), (230, 300), (300, 450)):
        sl = mW & (lhe >= lo) & (lhe < hi)
        f = lambda a, b: float(ttreco.coreGauss((a / b - 1)[sl & np.isfinite(a / b)])[0])
        out['ptOffsetSplit']['%d-%d' % (lo, hi)] = dict(n=int(sl.sum()), recoOverLhe=f(reco, lhe),
                                                        genAk8OverLhe=f(gpt, lhe), recoOverGenAk8=f(reco, gpt),
                                                        genHadVOverLhe=f(v, lhe), recoOverGenHadV=f(reco, v))
    for key in ('azimuth', 'ptBias', 'ptOffsetSplit'):
        print(key, out[key])
    print({k: (round(v['halfHeight'], 3), round(v['effFermionAbove05'], 4), round(v['effFermionBelowM05'], 4))
           for k, v in out['leptonicEdge'].items()})
    write('diagnostics', out)


SWITCH_COLUMNS = ('file', 'run', 'lumi', 'event', 'lep_eta', 'lep_phi', 'gen_lep_eta', 'gen_lep_phi', 'bHad_pt',
                  'bHad_eta', 'bHad_phi', 'bLep_pt', 'bLep_eta', 'bLep_phi', 'ak4_pt', 'ak4_eta', 'ak4_phi', 'ak4_b')


def wFlags(d, level, ptFloor):
    """ttreco.wRequirements flags of record rows d at 'reco' (ak8all_ jets, tagged AK4 jets as in categories) or 'gen'
    (gak8all_ jets with the ungroomed mass, the generator lepton, the top-decay b quarks above 30 GeV, |eta| < 2.5)."""
    from bvana import ttreco
    if level == 'reco':
        jets = dict(pt=d['ak8all_pt'], eta=d['ak8all_eta'], phi=d['ak8all_phi'], mass=d['ak8all_msoftdrop'],
                    id=d['ak8all_id'] > 0, overlap=d['ak8all_overlap'] > 0)
        e, p_ = np.asarray(d['ak4_eta'], float), np.asarray(d['ak4_phi'], float)
        with np.errstate(invalid='ignore'):
            clean = np.hypot(e - d['lep_eta'][:, None], (p_ - d['lep_phi'][:, None] + np.pi) % (2 * np.pi) - np.pi) > 0.4
            tag = (np.asarray(d['ak4_pt'], float) > 30) & clean & (np.asarray(d['ak4_b'], float) > ttreco.BWP)
        return ttreco.wRequirements(jets, (d['lep_eta'], d['lep_phi']), (e, p_, tag), ptFloor)
    jets = dict(pt=d['gak8all_pt'], eta=d['gak8all_eta'], phi=d['gak8all_phi'], mass=d['gak8all_mass'],
                id=np.ones(d['gak8all_pt'].shape, bool), overlap=None)
    be = np.stack([d['bHad_eta'], d['bLep_eta']], 1)
    bp = np.stack([d['bHad_phi'], d['bLep_phi']], 1)
    with np.errstate(invalid='ignore'):
        ok = (np.stack([d['bHad_pt'], d['bLep_pt']], 1) > 30) & (np.abs(be) < 2.5)
    return ttreco.wRequirements(jets, (d['gen_lep_eta'], d['gen_lep_phi']), (be, bp, ok), ptFloor)


def heldAmplitudes(r, ref):
    """(a1, a2) of azimuthEfficiency output r averaged over the cells with ref's inverse-variance weights and on the
    cells valid in both (azimuthTests.amplitudes' sign convention)."""
    import azimuthTests as az
    nC = len(az.C_EDGES) - 1
    cSign = np.where(np.arange(r['coef'].shape[0]) % nC < nC // 2, -1.0, 1.0)
    rel = r['relativeCells'][:, [0, 2]] * np.stack([cSign, np.ones_like(cSign)], 1)
    wv = 1 / ref['relativeCellsSigma'][:, [0, 2]] ** 2
    good = np.all(np.isfinite(rel), 1) & np.all(np.isfinite(wv), 1) & np.isfinite(ref['relativeCells'][:, 0])
    return np.sum(wv[good] * rel[good], 0) / wv[good].sum(0)


def switches(args):
    """Card E3: the W category's requirements removed one at a time, at reco and generator level on the same events."""
    import azimuthTests as az
    import recoilMaps as rm
    from bvana import samples, spin, ttreco
    sample = args.extra[0] if args.extra else 'pilot'
    keep = lambda k: k in SWITCH_COLUMNS or k.startswith('ak8all_') or k.startswith('gak8all_')
    if sample == 'pilot':
        t, info = wp4Data.ttTruth(XSEC_TT)
        R = {s: wp4Data.loadRecords(s, keep, r2=True) for s in (wp4Data.TT, wp4Data.SLICE)}
        rows = wp4Data.joinTT(t, R)
        d = {k: np.concatenate([R[s][k] for s in (wp4Data.TT, wp4Data.SLICE)]) for k in R[wp4Data.TT] if k != 'sumw'}
        row, floor = np.concatenate(rows), 180.0
        # the cached categories of round 1 (same rows): the known answer for the nominal W
        C = {s: loadCats(s) for s in (wp4Data.TT, wp4Data.SLICE)}
        catW = np.zeros(len(t['w']), bool)
        for s, rr in zip((wp4Data.TT, wp4Data.SLICE), wp4Data.joinTT(t, C)):
            catW[rr[C[s]['cat'] == 2]] = True
    else:
        T = wp4Data.loadTruth(wp4Data.NOSKIM)
        t = dict(T, w=T['genWeight'].astype(float))
        info = dict(n=len(t['w']))
        d = wp4Data.loadRecords(wp4Data.NOSKIM, keep)
        d.pop('sumw')
        row, floor, catW = samples.joinRows({k: t[k] for k in ('file', 'run', 'lumi', 'event')}, d), 0.0, None
    sig = np.isin(t['lepFlav'], (11, 13))
    n = len(t['w'])
    group = (t['event'] % 20).astype(int)
    out = dict(meta=provenance(sample=sample, stitch=info, ptFloor=floor), reco={}, gen={}, checks={})
    flags = {lv: wFlags(d, lv, floor) for lv in ('reco', 'gen')}
    removable = {'reco': ttreco.W_REMOVABLE, 'gen': tuple(r for r in ttreco.W_REMOVABLE if r != 'id')}
    variants = {}
    for lv in ('reco', 'gen'):
        for r in ('nominal',) + removable[lv]:
            sel = np.zeros(n, bool)
            sel[row] = ttreco.wSelect(flags[lv], () if r == 'nominal' else (r,))[0]
            variants[lv, r] = sel & sig
    # known answers: the nominal against the cached categories; the N-1 identity of every on-candidate removal
    nomRows, cand = ttreco.wSelect(flags['reco'])
    if catW is not None:
        out['checks']['nominalVsCategories'] = dict(onlyFlags=int((variants['reco', 'nominal'] & ~(catW & sig)).sum()),
                                                    onlyCategories=int((catW & sig & ~variants['reco', 'nominal']).sum()),
                                                    nominal=int(variants['reco', 'nominal'].sum()))
    at = lambda f: np.where(cand >= 0, f[np.arange(len(cand)), np.maximum(cand, 0)], False)
    ident = {}
    for r in ttreco.W_ON_CANDIDATE:
        others = [x for x in ttreco.W_ON_CANDIDATE if x != r]
        expect = (cand >= 0) & ~at(flags['reco'][r]) & np.all([at(flags['reco'][x]) for x in others], 0)
        added = ttreco.wSelect(flags['reco'], (r,))[0] & ~nomRows
        planted = ttreco.wSelect(flags['reco'], (r, others[0]))[0] & ~nomRows
        ident[r] = dict(identity=bool(np.array_equal(added, expect)), added=int(added.sum()),
                        plantedDoubleDrop=bool(np.array_equal(planted, expect)))
    out['checks']['nMinus1'] = ident
    # quantities: a1, a2 (held nominal weights) in the 80 cells; hadronic lab Delta(c) per charge at 300-450 GeV
    m = sig & (t['Wh_pt'] >= 200) & (t['Wh_pt'] < 450) & (np.abs(t['Wh_eta']) < 2.4)
    cells, nC = az.cellsOf(t['Wh_pt'][m], np.abs(t['Wh_eta'][m]), t['h_lab_c'][m], az.ETA_EDGES)
    phiM = t['h_lab_phi'][m]
    gm = group[m]
    ref = {lv: rm.azimuthEfficiency(cells, phiM, variants[lv, 'nominal'][m], nC) for lv in ('reco', 'gen')}
    hi = sig & (t['Wh_pt'] >= 300) & (t['Wh_pt'] < 450) & (np.abs(t['Wh_y']) < 2.4)
    th, ph = angles(t, 'h', 'lab', hi)

    def stats(sel, keepM, keepHi, lv):
        a = heldAmplitudes(rm.azimuthEfficiency(cells[keepM], phiM[keepM], sel[m][keepM], nC), ref[lv])
        dc = []
        for q in CHARGES:
            cq = chargeMask(t, q)[hi] & keepHi
            dc.append(ttreco.momentShift(th[cq], ph[cq], sel[hi][cq], t['w'][hi][cq])[1])
        return np.concatenate([a, dc])

    names = ['a1', 'a2', 'dc_lepMinus', 'dc_lepPlus']
    for lv in ('reco', 'gen'):
        for r in ('nominal',) + removable[lv]:
            def f(k, r=r, lv=lv):
                km, kh = k[m], k[hi]
                v = stats(variants[lv, r], km, kh, lv)
                return v if r == 'nominal' else np.concatenate([v, v - stats(variants[lv, 'nominal'], km, kh, lv)])
            full, sig_ = ttreco.jackknife(f, group)
            e = {nm: dict(value=float(full[i]), sigma=float(sig_[i])) for i, nm in enumerate(names)}
            if r != 'nominal':
                e['delta'] = {nm: dict(value=float(full[4 + i]), sigma=float(sig_[4 + i])) for i, nm in enumerate(names)}
            e['n'] = int(variants[lv, r][m].sum())
            if r != 'nominal':
                e['added'] = int((variants[lv, r] & ~variants[lv, 'nominal'])[m].sum())
                e['removed'] = int((~variants[lv, r] & variants[lv, 'nominal'])[m].sum())
            out[lv][r] = e
            print(lv, r, {k: (round(v['value'], 4), round(v['sigma'], 4)) for k, v in e.get('delta', e).items() if k in names},
                  flush=True)
    # reco - twin of each selection itself (not of its delta), paired
    for r in ('nominal',) + removable['gen']:
        full, sig_ = ttreco.jackknife(lambda k, r=r: stats(variants['reco', r], k[m], k[hi], 'reco') -
                                      stats(variants['gen', r], k[m], k[hi], 'gen'), group)
        out.setdefault('levelDiff', {})[r] = {nm: dict(value=float(full[i]), sigma=float(sig_[i]))
                                              for i, nm in enumerate(names)}
    # reco - gen, paired, per removal and for the nominal selections
    for r in ('nominal',) + removable['gen']:
        def f(k, r=r):
            km, kh = k[m], k[hi]
            dr = stats(variants['reco', r], km, kh, 'reco') - (0 if r == 'nominal' else stats(variants['reco', 'nominal'], km, kh, 'reco'))
            dg = stats(variants['gen', r], km, kh, 'gen') - (0 if r == 'nominal' else stats(variants['gen', 'nominal'], km, kh, 'gen'))
            return dr - dg
        full, sig_ = ttreco.jackknife(f, group)
        out.setdefault('recoMinusGen', {})[r] = {nm: dict(value=float(full[i]), sigma=float(sig_[i]))
                                                  for i, nm in enumerate(names)}
    # planted requirement on the nominal reco W (the fit's response), and its sign-blind defect
    rng = np.random.default_rng(20261217)
    u = rng.uniform(size=n)
    s_ = np.sign(t['h_lab_c'])
    nomR = rm.azimuthEfficiency(cells, phiM, variants['reco', 'nominal'][m], nC)
    cSign = np.where(np.arange(nomR['coef'].shape[0]) % (len(az.C_EDGES) - 1) < (len(az.C_EDGES) - 1) // 2, -1.0, 1.0)
    b = 0.1
    a1c, a2c = nomR['relativeCells'][:, 0] * cSign, nomR['relativeCells'][:, 2]
    predCells = (a1c + b + a2c * b / 2) / (1 + a1c * b / 2)
    wv = 1 / nomR['relativeCellsSigma'][:, 0] ** 2
    good = np.isfinite(predCells) & np.isfinite(wv)
    pred = float(np.sum(wv[good] * predCells[good]) / wv[good].sum())
    for tag, term in (('planted', s_ * np.cos(t['h_lab_phi'])), ('plantedNoSign', np.cos(t['h_lab_phi']))):
        keepP = variants['reco', 'nominal'] & (u < 0.9 * (1 + b * term) / 1.1)

        def f(k):
            km = k[m]
            return heldAmplitudes(rm.azimuthEfficiency(cells[km], phiM[km], keepP[m][km], nC), ref['reco'])[0] - \
                heldAmplitudes(rm.azimuthEfficiency(cells[km], phiM[km], variants['reco', 'nominal'][m][km], nC), ref['reco'])[0]
        full, sig_ = ttreco.jackknife(f, group)
        out['checks'][tag] = dict(delta=float(full), sigma=float(sig_),
                                  predicted=(pred - heldAmplitudes(nomR, ref['reco'])[0]) if tag == 'planted' else 0.0)
    # the jackknife error of one delta against 100 bootstrap replicas (events resampled with replacement)
    selN, selW = variants['reco', 'nominal'][m], variants['reco', 'window'][m]
    dA1 = lambda i: (heldAmplitudes(rm.azimuthEfficiency(cells[i], phiM[i], selW[i], nC), ref['reco'])[0] -
                     heldAmplitudes(rm.azimuthEfficiency(cells[i], phiM[i], selN[i], nC), ref['reco'])[0])
    boot = [dA1(rng.integers(0, len(selN), len(selN))) for _ in range(100)]
    out['checks']['bootstrapWindowA1'] = dict(jackknifeSigma=out['reco']['window']['delta']['a1']['sigma'],
                                              bootstrapSigma=float(np.std(boot, ddof=1)), replicas=100)
    print(out['checks'])
    write('switches_%s' % sample, out)


def closurefine(args):
    """Card E3: the R_AK8 m(tt) closure with the true columns also split below 700 GeV (wp4_closurefine)."""
    t, info, c = ttWithCats()
    T = {k: v[c['row']] for k, v in t.items()}
    m = catMasks(c)['R_AK8'] & np.isin(T['lepFlav'], (11, 13)) & np.isfinite(c['chi2'])
    r = migrationResult(T, c, m, 'R_AK8', c['event'] % 2 == 0, fineBelow=True)['mtt']
    keep = {k: v for k, v in r.items() if k.startswith('closure')}
    print({k: (round(v['chi2'], 1), v['ndf']) for k, v in keep.items()})
    write('closurefine', dict(meta=provenance(stitch=info), closures=keep))


def widths():
    import json
    import anResults
    with open(os.path.join(anResults.RESULTS, 'result_wp4_widths.json')) as f:   # the committed widths (round 1)
        r = json.load(f)
    return r.get('result', r)['sigmaW']


def shiftsWithCov(t, sel, group, bname, cut, extra=None):
    """{(charge, side, frame): (Delta (9,), its influence covariance (9, 9))} of the events of truth bin cut (a
    20-group jackknife covariance inflates an 8-dimensional chi2 by about 19/10)."""
    from bvana import ttreco
    out = {}
    for q in CHARGES:
        m = inBin(t, cut) & chargeMask(t, q) & (True if extra is None else extra)
        for w in ('h', 'l'):
            for frame in ('lab', 'top'):
                th, ph = angles(t, w, frame, m)
                s, wt = sel[m], t['w'][m]
                out[q, w, frame] = ttreco.momentShift(th, ph, s, wt, cov=True)
    return out


def pairChi2(a, b):
    """(chi2 p-value, pulls, correlation) of the 8 non-constant Delta_a of two independent samples."""
    from scipy import stats as st
    diff, cov = (a[0] - b[0])[1:], (a[1] + b[1])[1:, 1:]
    chi2 = float(diff @ np.linalg.solve(cov, diff))
    sd = np.sqrt(np.diag(cov))
    return float(st.chi2.sf(chi2, 8)), diff / sd, cov / np.outer(sd, sd)


def nullcal(args):
    """Card E2's null calibrated at the noskim sample's size: the pilot's inclusive TTtoLNu2Q split into 11 disjoint
    parts (event number mod 11, about the noskim's 884k events each), R_AK8 of each part against the rest; with
    WP4_PERMCAL=<bin>,<bin> also the permutation test of each part in those bins (WP4_NPERM, default 500)
    (wp4_nullcal)."""
    from scipy import stats as st
    from bvana import samples
    sigmaW = widths()
    d = wp4Data.loadRecords(wp4Data.TT, lambda k: k in CAT_COLUMNS)
    q = categorise(d, sigmaW, subjets=False)
    T = wp4Data.loadTruth(wp4Data.TT)
    t = dict(T, w=T['genWeight'].astype(float))
    rows = samples.joinRows({k: t[k] for k in ('file', 'run', 'lumi', 'event')}, d)
    sel = np.zeros(len(t['w']), bool)
    sel[rows] = (q['cat'] == 3) & d['r4_has']
    sel &= np.isin(t['lepFlav'], (11, 13))
    part = (t['event'] % 11).astype(int)
    out = dict(meta=provenance(sample='TTtoLNu2Q inclusive, 11 parts'), p={})
    for bname, cut in bins('R'):
        ps = []
        for k in range(11):
            a = shiftsWithCov(t, sel, None, bname, cut, extra=part == k)
            b = shiftsWithCov(t, sel, None, bname, cut, extra=part != k)
            ps.extend(pairChi2(a[key], b[key])[0] for key in a)
        out['p'][bname] = ps
        print(bname, 'KS', round(st.kstest(ps, 'uniform').pvalue, 4), 'below 0.01:', int(np.sum(np.array(ps) < 0.01)),
              'of', len(ps), 'min', min(ps), flush=True)
    allp = np.concatenate(list(out['p'].values()))
    out['pooled'] = dict(n=len(allp), ksP=float(st.kstest(allp, 'uniform').pvalue), nBelow001=int(np.sum(allp < 0.01)),
                         nBelow1e3=int(np.sum(allp < 1e-3)))
    print(out['pooled'], flush=True)
    if os.environ.get('WP4_PERMCAL'):
        # the permutation test on the same parts, in the bins where the asymptotic test is anti-conservative
        sub = lambda m: dict(t={k: v[m] for k, v in t.items() if np.ndim(v) == 1 and len(v) == len(m)}, R_AK8=sel[m])
        names = os.environ['WP4_PERMCAL'].split(',')
        out['permutation'] = {}
        for k in range(11):
            r = permutationNull(sub(part == k), sub(part != k), [b for b in bins('R') if b[0] in names],
                                int(os.environ.get('WP4_NPERM', 500)))
            for b, v in r.items():
                out['permutation'].setdefault(b, []).append(v['pSum'])
        print('permutation p of the sum per part', out['permutation'])
    write('nullcal', out)


def permutationNull(N, P, binList, nPerm0):
    """Card E2: noskim R_AK8 against pilot R_AK8 per truth bin and lepton charge by ttreco.shiftPermutationTest
    (the four angle sets h/l x lab/top), labels exchanged within the bin; per bin the sum of the eight chi2 against its
    permutation distribution (the two charges permuted independently)."""
    from bvana import spin, ttreco
    rng = np.random.default_rng(20261218)
    res = {}
    perBin = dict(x.split(':') for x in os.environ.get('WP4_NPERM_BIN', '').split(',') if x)
    for bname, cut in binList:
        nPerm = int(perBin.get(bname, nPerm0))
        obsSum, permSum, keys = 0.0, 0.0, {}
        for q in CHARGES:
            mN, mP = inBin(N['t'], cut) & chargeMask(N['t'], q), inBin(P['t'], cut) & chargeMask(P['t'], q)
            Y = np.stack([np.concatenate([spin.testFunctions(*angles(N['t'], w, f, mN)),
                                          spin.testFunctions(*angles(P['t'], w, f, mP))], axis=1).astype(np.float32)
                          for w in ('h', 'l') for f in ('lab', 'top')])
            sel = np.concatenate([N['R_AK8'][mN], P['R_AK8'][mP]])
            wt = np.concatenate([N['t']['w'][mN], P['t']['w'][mP]])
            label = np.arange(len(sel)) < int(mN.sum())
            obs, perm = ttreco.shiftPermutationTest(Y, sel, wt, label, nPerm, rng)
            for i, k in enumerate(('h_lab', 'h_top', 'l_lab', 'l_top')):
                keys['%s/%s' % (q, k)] = dict(chi2=float(obs[i]), p=float((1 + np.sum(perm[:, i] >= obs[i])) / (1 + nPerm)))
            obsSum, permSum = obsSum + obs.sum(), permSum + perm.sum(1)
        k = int(np.sum(permSum >= obsSum))
        res[bname] = dict(keys=keys, chi2Sum=float(obsSum), pSum=float((1 + k) / (1 + nPerm)), nPerm=nPerm,
                          pSumMcError=float(np.sqrt(max(k, 1) * (1 - k / nPerm)) / (1 + nPerm)))
        print(bname, 'permutation p of the sum %.4f' % res[bname]['pSum'],
              {k: round(v['p'], 3) for k, v in keys.items()}, flush=True)
    return res


def nullcompare(args):
    """Card E2: the noskim null against the calibration of wp4_nullcal (same VPOL_RESULTS): per bin the smallest p and
    the Fisher sum of the 8 keys against the same statistics of each calibration part; the noskim p transformed by the
    calibration's empirical CDF per bin, KS (wp4_nullcompare)."""
    import json
    import anResults
    from scipy import stats as st
    rd = lambda name: (lambda r: r.get('result', r))(json.load(open(os.path.join(
        os.environ.get('VPOL_RESULTS', anResults.RESULTS), 'result_wp4_%s.json' % name))))
    n, c = rd('noskim'), rd('nullcal')
    names = list(n['eff'])
    p = np.array(n['null']['nominal']['chi2p']).reshape(len(names), 8)
    out = dict(meta=provenance(), bins={})
    u = []
    for i, b in enumerate(names):
        cal = np.array(c['p'][b]).reshape(11, 8)
        fisher = lambda x: float(-np.sum(np.log(x)))
        out['bins'][b] = dict(minP=float(p[i].min()), rankMin=int(1 + np.sum(cal.min(1) <= p[i].min())),
                              fisher=fisher(p[i]), rankFisher=int(1 + np.sum([fisher(x) >= fisher(p[i]) for x in cal])),
                              parts=11)
        u.extend(np.mean(cal.ravel()[None, :] <= p[i][:, None], 1))
    u = np.array(u).reshape(len(names), 8)
    out['ksCalibrated'] = float(st.kstest(u.ravel(), 'uniform').pvalue)
    out['ksCalibratedWithout300'] = float(st.kstest(np.delete(u, names.index('pt300-450'), 0).ravel(), 'uniform').pvalue)
    out['ksRawWithout300'] = float(st.kstest(np.delete(p, names.index('pt300-450'), 0).ravel(), 'uniform').pvalue)
    print(json.dumps(out, indent=1))
    write('nullcompare', out)


def tprime(args):
    """Card E1: T' (no three-subjet mass) against T on the pilot TTtoLNu2Q (records with constituents): W(T') = W(T),
    T' contains T, R(T') within R(T), and T' minus T against R_AK8 (wp4_tprime)."""
    keep = lambda k: k in CAT_COLUMNS
    d = wp4Data.loadRecords(wp4Data.TT, keep)
    sigmaW = widths()
    a, b = categorise(d, sigmaW, subjets=True), categorise(d, sigmaW, subjets=False)
    res = dict(rows=len(d['event']), W_equal=bool(np.array_equal(a['cat'] == 2, b['cat'] == 2)),
               Tprime_contains_T=bool(np.all(b['cat'][a['cat'] == 1] == 1)),
               RTprime_within_RT=bool(np.all(a['cat'][b['cat'] == 3] == 3)),
               TprimeMinusT=int(np.sum((b['cat'] == 1) & (a['cat'] != 1))),
               RAK8=int(np.sum((a['cat'] == 3) & d['r4_has'])),
               TprimeMinusTfromR=int(np.sum((b['cat'] == 1) & (a['cat'] == 3))))
    res['fractionOfRAK8'] = res['TprimeMinusT'] / res['RAK8']
    print(res)
    write('tprime', dict(meta=provenance(sample=wp4Data.TT), result=res))


def noskim(args):
    """Card E2: R without the AK8 requirement on the unskimmed TTtoLNu2Q; the null against the pilot's R_AK8."""
    from scipy import stats as st
    from bvana import samples
    sigmaW = widths()
    keep = lambda k: k in CAT_COLUMNS
    sets = {}
    for name, sample in (('noskim', wp4Data.NOSKIM), ('pilot', wp4Data.TT)):
        d = wp4Data.loadRecords(sample, keep)
        q = categorise(d, sigmaW, subjets=False)
        T = wp4Data.loadTruth(sample)
        t = dict(T, w=T['genWeight'].astype(float))
        rows = samples.joinRows({k: t[k] for k in ('file', 'run', 'lumi', 'event')}, d)
        sig = np.isin(t['lepFlav'], (11, 13))
        n = len(t['w'])
        cat, has, corr = np.zeros(n, np.int8), np.zeros(n, bool), np.zeros(n, bool)
        cat[rows], has[rows], corr[rows] = q['cat'], d['r4_has'], q['correct']
        sets[name] = dict(t=t, R=(cat == 3) & sig, R_AK8=(cat == 3) & has & sig, correct=corr, rows=rows, q=q, d=d,
                          nRecords=len(d['event']), nTruth=n, joined=int(len(rows)))
        print(name, 'records', len(d['event']), 'truth', n, flush=True)
    N, P = sets['noskim'], sets['pilot']
    out = dict(meta=provenance(samples=dict(noskim=wp4Data.NOSKIM, pilot='TTtoLNu2Q inclusive (no stitch)')),
               eff={}, shifts={}, null={}, nested={}, bAssign={}, joined={k: dict(records=v['nRecords'], joined=v['joined'])
                                                                       for k, v in sets.items()})
    arrays = {}
    gN, gP = (N['t']['event'] % 20).astype(int), (P['t']['event'] % 20).astype(int)
    binsR = bins('R')
    sh = {}
    for bname, cut in binsR:
        sh['N_R', bname] = shiftsWithCov(N['t'], N['R'], gN, bname, cut)
        sh['N_AK8', bname] = shiftsWithCov(N['t'], N['R_AK8'], gN, bname, cut)
        sh['P_AK8', bname] = shiftsWithCov(P['t'], P['R_AK8'], gP, bname, cut)
        m = inBin(N['t'], cut)
        out['eff'][bname] = dict(R=float(N['R'][m].sum() / m.sum()), R_AK8=float(N['R_AK8'][m].sum() / m.sum()),
                                 nR=int(N['R'][m].sum()), nR_AK8=int(N['R_AK8'][m].sum()),
                                 pilotR_AK8=float(P['R_AK8'][inBin(P['t'], cut)].sum() / inBin(P['t'], cut).sum()))
        for key, (d_, c_) in sh['N_R', bname].items():
            out['shifts']['%s/%s/%s_%s' % (bname, key[0], key[1], key[2])] = dict(delta=d_.tolist(),
                                                                                   sigma=np.sqrt(np.diag(c_)).tolist())
        mm = m & N['R']
        e2 = [np.linspace(-1, 1, 21), np.linspace(-np.pi, np.pi, 13)]
        for w in ('h', 'l'):
            c_, p_ = N['t']['%s_lab_c' % w], N['t']['%s_lab_phi' % w]
            arrays['map_R_%s_%s_all' % (bname, w)] = np.histogram2d(c_[m], p_[m], e2, weights=N['t']['w'][m])[0]
            arrays['map_R_%s_%s_sel' % (bname, w)] = np.histogram2d(c_[mm], p_[mm], e2, weights=N['t']['w'][mm])[0]

    def nullSet(pairs):
        chi2p, pulls, covs = [], [], []
        for a, b in pairs:
            for key in sh[a]:
                p_, z_, c_ = pairChi2(sh[a][key], sh[b][key])
                chi2p.append(p_)
                pulls.extend(z_.tolist())
                covs.append(c_)
        pulls = np.array(pulls)
        rng = np.random.default_rng(5)
        sim = np.concatenate([rng.multivariate_normal(np.zeros(8), c, size=4000) for c in covs], axis=1)
        rms = np.sqrt(np.mean(sim ** 2, 1))
        return dict(n=len(chi2p), ksP=float(st.kstest(chi2p, 'uniform').pvalue), nBelow001=int(np.sum(np.array(chi2p) < 0.01)),
                    pullRms=float(np.sqrt(np.mean(pulls ** 2))), nullRms95=np.percentile(rms, [2.5, 97.5]).tolist(),
                    maxAbsPull=float(np.abs(pulls).max()),
                    pMaxAbs=float(np.mean(np.abs(sim).max(1) >= np.abs(pulls).max())), chi2p=chi2p)
    names = [b for b, _ in binsR]
    out['null']['nominal'] = nullSet([(('N_AK8', b), ('P_AK8', b)) for b in names])
    ptNames = [b for b in names if '_absy' not in b and b != 'pt0-450']
    out['null']['plantedNeighbour'] = nullSet([(('N_AK8', a), ('P_AK8', b)) for a, b in zip(ptNames, ptNames[1:] + ptNames[:1])])
    print({k: {x: y for x, y in v.items() if x != 'chi2p'} for k, v in out['null'].items()}, flush=True)
    # pt0-450 (about 4k selected events) is left to the asymptotic test, valid at that size
    out['null']['permutation'] = permutationNull(N, P, [(b, c) for b, c in binsR if b != 'pt0-450'],
                                                 int(os.environ.get('WP4_NPERM', 2000)))
    # R against its R_AK8 subset within the noskim sample (nested: paired jackknife)
    from bvana import ttreco
    for bname, cut in binsR:
        for q in CHARGES:
            m = inBin(N['t'], cut) & chargeMask(N['t'], q)
            th, ph = angles(N['t'], 'h', 'lab', m)
            sR, sA, wt = N['R'][m], N['R_AK8'][m], N['t']['w'][m]
            d_, e_ = ttreco.jackknife(lambda k: ttreco.momentShift(th[k], ph[k], sA[k], wt[k]) -
                                      ttreco.momentShift(th[k], ph[k], sR[k], wt[k]), gN[m])
            out['nested']['%s/%s/h_lab' % (bname, q)] = dict(delta=d_.tolist(), sigma=e_.tolist())
    # card B: the R b assignment and correct candidates (e/mu R candidates with a finite chi2)
    for name, S in sets.items():
        q, rows = S['q'], S['rows']
        lf = S['t']['lepFlav'][rows]
        for cname, mk in (('R', q['cat'] == 3), ('R_AK8', (q['cat'] == 3) & S['d']['r4_has'])):
            mm = mk & np.isin(lf, (11, 13)) & np.isfinite(q['chi2'])
            out['bAssign']['%s/%s' % (name, cname)] = dict(n=int(mm.sum()), correct=float(q['correct'][mm].mean()),
                                                         bLepOK=float(np.mean(q['bLepOK'][mm])),
                                                         bHadOK=float(np.mean(q['bHadOK'][mm])),
                                                         bothB=float(np.mean(q['bLepOK'][mm] & q['bHadOK'][mm])))
    print(out['bAssign'])
    # card D: R's migrations on the noskim sample
    q, rows = N['q'], N['rows']
    T = {k: v[rows] for k, v in N['t'].items()}
    c = dict(q, event=N['d']['event'])
    m = (q['cat'] == 3) & np.isin(T['lepFlav'], (11, 13)) & np.isfinite(q['chi2'])
    out['migrations'] = migrationResult(T, c, m, 'R', c['event'] % 2 == 0, fineBelow=True)
    write('noskim', out, arrays)


QCD_XSEC_SUMMARIES = ['/uscms_data/d3/srothman/vpolgen/scratch_claude/wp4/xsec/summary.txt',
                      '/uscms_data/d3/srothman/vpolgen/scratch_claude/wp4/xsec/summary_bc.txt']
QCD_FILTER = {'Mu': 'MuEnriched', 'EM': 'EMEnriched', 'bcToE': 'bcToE'}
NONISO_PT = {'mu': 55.0, 'e': 120.0}       # the non-isolated channels' lepton thresholds (card C)


def qcdXsec():
    """{(filter, pT bin): sigma x filter efficiency in pb} from the GenXSecAnalyzer summaries (card C)."""
    out = {}
    for path in QCD_XSEC_SUMMARIES:
        for line in open(path):
            if 'final cross section' in line:
                f, b = line.split()[:2]
                out[f, b] = float(line.split('final cross section =')[1].split()[0])
    return out


def qcdSamples(keep):
    """(sample, records, weight per 100 fb^-1, lepton flavour 'mu'/'e', own-channel mask) of every QCD sample of
    20261217_vpolttsemi-wp4qcdall: muon channels from MuEnriched, electron channels from EMEnriched and bcToE (card C)."""
    xs = qcdXsec()
    work = '/uscms_data/d3/srothman/boostedV/simulation/production/work/20261217_vpolttsemi-wp4qcdall'
    for sample in sorted(os.listdir(work)):
        if not sample.startswith('QCD_'):
            continue
        b, f = sample[len('QCD_PT-'):].rsplit('_', 1)
        d = wp4Data.loadRecords(sample, lambda k: keep(k) or k in ('channel', 'genWeight', 'puWeight', 'muSF_nominal'))
        w = d['genWeight'] * d['puWeight'] * d['muSF_nominal'] * xs[QCD_FILTER[f], b] * 1e3 * wp4Data.LUMI / d['sumw']
        flav = np.where(np.isin(d['channel'], (0, 2)), 'mu', 'e')
        yield sample, d, w, flav, (flav == 'mu') == (f == 'Mu')


WIDE_COLUMNS = {'run', 'lumi', 'event', 'genWeight', 'puWeight', 'muSF_nominal', 'lep_eta', 'lep_phi', 'r4_has',
                'r4_contained', 'r4_dRb', 'q1_eta', 'q1_phi', 'q2_eta', 'q2_phi', 'bHad_eta', 'bHad_phi'} | \
    {'ak4_' + k for k in ('pt', 'eta', 'phi', 'mass', 'b', 'dRq1', 'dRq2', 'dRbHad', 'dRbLep')} | \
    {'r4_jet_' + k for k in ('pt', 'eta', 'phi', 'msoftdrop', 'sdPt', 'sdEta', 'sdPhi')}
WIDE_SELECTIONS = ('nominal', 'sd20', 'noWindow', 'pairR1.2', 'pairR1.5', 'plantedWindow60')
WIDE_CLASSES = ('Wcontained', 'Wpair', 'partialW', 'topJet', 'otherJet')


def wideSelections(d):
    """Card E5: per record row the W-category masks of WIDE_SELECTIONS on the categories' candidate (r4_jet), the
    candidate's truth class (WIDE_CLASSES, index; tt only) and the candidate's p_T."""
    from bvana import ttreco
    n = len(d['event'])
    col = lambda k: np.asarray(d[k], float)
    pt, eta, phi, msd = (col('r4_jet_' + k) for k in ('pt', 'eta', 'phi', 'msoftdrop'))
    has = np.asarray(d['r4_has'], bool)
    e4, p4 = col('ak4_eta'), col('ak4_phi')
    dphi = lambda a, b: (a - b + np.pi) % (2 * np.pi) - np.pi
    with np.errstate(invalid='ignore'):
        clean = np.hypot(e4 - col('lep_eta')[:, None], dphi(p4, col('lep_phi')[:, None])) > 0.4
        tag = (col('ak4_pt') > 30) & clean & (col('ak4_b') > ttreco.BWP)
        f = ttreco.wRequirements(dict(pt=pt[:, None], eta=eta[:, None], phi=phi[:, None], mass=msd[:, None],
                                      id=np.ones((n, 1), bool), overlap=np.zeros((n, 1), bool)),
                                 (d['lep_eta'], d['lep_phi']), (e4, p4, tag))
        base = has & f['noBIn'][:, 0] & f['bOut'][:, 0]
        win = (msd > 65) & (msd < 105)
        notT = ~((pt > 400) & (msd > 140) & (msd < 220))
        sel = dict(nominal=base & win, sd20=base & (msd > 20) & notT, noWindow=base & notT,
                   plantedWindow60=base & (msd > 60) & (msd < 105))
        sd = tuple(col('r4_jet_' + k) for k in ('sdPt', 'sdEta', 'sdPhi')) + (msd,)
        ak4 = tuple(col('ak4_' + k) for k in ('pt', 'eta', 'phi', 'mass', 'b'))
        partner = {}
        for R in (1.2, 1.5):
            idx, mpair = ttreco.wPartner((eta, phi), sd, ak4, (col('lep_eta'), col('lep_phi')), R)
            pairOK = (idx >= 0) & (mpair > 65) & (mpair < 105)
            sel['pairR%g' % R] = base & (win | pairOK)
            partner[R] = np.where(base & ~win & pairOK, idx, -1)
        dq = [np.hypot(eta - col(q + '_eta'), dphi(phi, col(q + '_phi'))) < 0.8 for q in ('q1', 'q2')]
        # the committed classes: contained = the records' flag (GenHadV match), b = any top-decay b within 0.8
        bIn = col('r4_dRb') < 0.8
        cont = np.asarray(d['r4_contained'], bool)
        cls = np.where(bIn, 3, np.where(cont, 0, np.where(dq[0] | dq[1], 2, 4)))
        r = np.arange(n)
        cl = {}
        for R, idx in partner.items():
            k = np.maximum(idx, 0)
            a4 = lambda c: col('ak4_' + c)[r, k]
            inPair = (idx >= 0) & ~bIn & ~(a4('dRbHad') < 0.4) & ~(a4('dRbLep') < 0.4) & \
                ((dq[0] & (a4('dRq2') < 0.4)) | (dq[1] & (a4('dRq1') < 0.4)))
            cl['pairR%g' % R] = np.where(inPair, 1, cls)
    return sel, cls, cl, pt, (dq[0] & dq[1])


def widebkg(args):
    """Card E5: background yields and composition of the W category for the nominal window, (a) m_SD > 20 GeV and no
    window, (b) the AK8 + AK4 pair (wp4_widebkg)."""
    import json
    import anResults
    import make_fullsim as fs
    import yaml
    xs = yaml.safe_load(open(fs.XSEC))
    key = {s_: k for s_, k, _ in fs.SAMPLES}
    ptBins = {'all': (200, np.inf), 'pt200-300': (200, 300), 'pt300-450': (300, 450)}
    table = {s_: {b: {} for b in ptBins} for s_ in WIDE_SELECTIONS}
    checks = {}

    def add(sel, ptc, label, w, cls=None, clsBy=None):
        for s_ in WIDE_SELECTIONS:
            for b, (lo, hi) in ptBins.items():
                m = sel[s_] & (ptc >= lo) & (ptc < hi)
                if cls is None:
                    table[s_][b][label] = dict(yield100=float(w[m].sum()), n=int(m.sum()))
                    continue
                c = clsBy.get(s_, cls)
                for i, name in enumerate(WIDE_CLASSES):
                    mm = m & (c == i)
                    table[s_][b]['%s_%s' % (label, name)] = dict(yield100=float(w[mm].sum()), n=int(mm.sum()))
    # tt l+jets: the stitched truth weights of wp4_yields; e/mu at the LHE by candidate class, tau+jets apart
    t, info = wp4Data.ttTruth(XSEC_TT)
    R = {s_: wp4Data.loadRecords(s_, lambda k: k in WIDE_COLUMNS) for s_ in (wp4Data.TT, wp4Data.SLICE)}
    rows = np.concatenate(wp4Data.joinTT(t, R))
    d = {k: np.concatenate([R[s_][k] for s_ in (wp4Data.TT, wp4Data.SLICE)]) for k in R[wp4Data.TT] if k != 'sumw'}
    del R
    sel, cls, cl, ptc, cont = wideSelections(d)
    w = t['w'][rows] * d['puWeight'] * d['muSF_nominal']
    emu = np.isin(t['lepFlav'][rows], (11, 13))
    hasC = np.asarray(d['r4_has'], bool)
    checks['containedFlag'] = dict(rows=int(hasC.sum()),
                                   disagree=int(np.sum(hasC & (cont != np.asarray(d['r4_contained'], bool)))))
    add({k: v & emu for k, v in sel.items()}, ptc, 'tt_emu', w, cls, cl)
    add({k: v & ~emu for k, v in sel.items()}, ptc, 'tt_tau', w)
    # the committed yields' W classes from the categories' 'correct' (contained, b outside 0.8)
    corr = np.asarray(d['r4_contained'], bool) & (np.asarray(d['r4_dRb'], float) > 0.8)
    checks['classVsSignal'] = dict(class0=int((sel['nominal'] & emu & (cls == 0)).sum()),
                                   signal=int((sel['nominal'] & emu & corr).sum()))
    checks['nominalVsYields'] = {'signal': int((sel['nominal'] & emu & corr).sum()),
                                 'tt_emu_other': int((sel['nominal'] & emu & ~corr).sum()),
                                 'plantedWindow60_signal': int((sel['plantedWindow60'] & emu & corr).sum())}
    del d
    for sample in SAMPLES[2:]:
        d = wp4Data.loadRecords(sample, lambda k: k in WIDE_COLUMNS)
        sel, cls, cl, ptc, _ = wideSelections(d)
        w = wp4Data.recordWeights(d, xs[key[sample]]['xsec'])
        add(sel, ptc, sample, w)
        checks['nominalVsYields'][sample] = int(sel['nominal'].sum())
        checks['nominalVsYields']['plantedWindow60_' + sample] = int(sel['plantedWindow60'].sum())
        print(sample, int(sel['nominal'].sum()), int(sel['noWindow'].sum()), flush=True)
        del d
    for sample, d, w, flav, own in qcdSamples(lambda k: k in WIDE_COLUMNS):
        iso = own & (d['channel'] < 2)
        sel, cls, cl, ptc, _ = wideSelections(d)
        add({k: v & iso for k, v in sel.items()}, ptc, sample, w)
    with open(os.path.join(anResults.RESULTS, 'result_wp4_yields.json')) as fh:
        y = json.load(fh)
    y = y.get('result', y)['table']['W']
    want = {k: v['n'] for k, v in y.items() if k not in ('total', 'tt_tau_correct', 'tt_tau_other')}
    got = checks['nominalVsYields']
    checks['nominalIdentical'] = all(got.get(k) == v for k, v in want.items())
    checks['plantedIdentical'] = all(got.get('plantedWindow60_' + k) == v for k, v in want.items()
                                     if k != 'tt_emu_other')
    checks['committed'] = want
    # summaries: totals, purity (W contained; plus W in the pair for (b)), shares of the groups
    groups = {'tt_Wcontained': ['tt_emu_Wcontained'], 'tt_Wpair': ['tt_emu_Wpair'],
              'tt_partialW': ['tt_emu_partialW'], 'tt_topJet': ['tt_emu_topJet'], 'tt_otherJet': ['tt_emu_otherJet'],
              'tt_tau': ['tt_tau'], 'tt_dilepton_alljets': ['TTto2L2Nu', 'TTto4Q'],
              'singleTop': [x for x in SAMPLES if x.startswith(('TW', 'TbarW', 'TBbar', 'TbarB'))],
              'VV': ['WWtoLNu2Q', 'WZtoLNu2Q', 'WZto2L2Q'], 'Wjets': [x for x in SAMPLES if x.startswith('WtoLNu')],
              'DY': [x for x in SAMPLES if x.startswith('DY')], 'QCD': None}
    summary = {}
    for s_ in WIDE_SELECTIONS:
        summary[s_] = {}
        for b in ptBins:
            T_ = table[s_][b]
            tot = sum(v['yield100'] for v in T_.values())
            g = {}
            for gname, members in groups.items():
                keys = [k for k in T_ if k.startswith('QCD_')] if members is None else members
                g[gname] = dict(yield100=sum(T_[k]['yield100'] for k in keys if k in T_),
                                n=sum(T_[k]['n'] for k in keys if k in T_))
            for v in g.values():
                v['share'] = v['yield100'] / tot if tot else float('nan')
            summary[s_][b] = dict(total=tot, groups=g,
                                  purity=(g['tt_Wcontained']['yield100'] + g['tt_Wpair']['yield100']) / tot)
        a = summary[s_]['all']
        print(s_, 'total %.0f purity %.3f' % (a['total'], a['purity']),
              {k: round(v['share'], 3) for k, v in a['groups'].items()}, flush=True)
    print(checks)
    write('widebkg', dict(meta=provenance(stitch=info, weights='as wp4_yields; QCD as wp4_qcd', lumi_fb=wp4Data.LUMI),
                          table=table, summary=summary, checks=checks))


def qcd(args):
    """Card E4: QCD MC per category, lepton flavour and charge in the isolated and non-isolated regions; the transfer
    factor on the common lepton phase space with its closure and flavour-swap plant; the production size (wp4_qcd)."""
    import json
    import anResults
    from scipy import stats as st
    sigmaW = widths()
    keep = lambda k: k in CAT_COLUMNS or k in ('channel',)
    rows = []
    for sample, d, w, flav, own in qcdSamples(keep):
        q = categorise(d, sigmaW, subjets=False)
        e, p_ = np.asarray(d['ak4_eta'], float), np.asarray(d['ak4_phi'], float)
        with np.errstate(invalid='ignore'):
            clean = np.hypot(e - d['lep_eta'][:, None], (p_ - d['lep_phi'][:, None] + np.pi) % (2 * np.pi) - np.pi) > 0.4
            n4 = np.sum((np.asarray(d['ak4_pt'], float) > 30) & clean, 1)
        rows.append(dict(sample=np.full(int(own.sum()), sample), w=w[own], channel=d['channel'][own], flav=flav[own], lepPt=d['lep_pt'][own],
                         charge=d['lep_charge'][own], cat=q['cat'][own], has=d['r4_has'][own],
                         presel=(d['r4_has'] | (n4 >= 4))[own]))
        print(sample, len(d['event']), 'rows', int(own.sum()), 'own channel', flush=True)
    D = {k: np.concatenate([r[k] for r in rows]) for k in rows[0]}
    iso = D['channel'] < 2
    above = D['lepPt'] > np.where(D['flav'] == 'mu', NONISO_PT['mu'], NONISO_PT['e'])
    cats = {'T': D['cat'] == 1, 'W': D['cat'] == 2, 'R': D['cat'] == 3, 'R_AK8': (D['cat'] == 3) & D['has'],
            'presel': D['presel']}
    with open(os.path.join(anResults.RESULTS, 'result_wp4_yields.json')) as fh:
        ytab = json.load(fh)
    ytab = ytab.get('result', ytab)['table']
    ul = lambda n: float(st.chi2.ppf(0.95, 2 * (n + 1)) / 2)     # 95% CL Poisson upper limit on the count

    def summ(m, fl):
        w = D['w'][m]
        n = int(m.sum())
        # without events: the mean weight of the flavour's isolated rows (the scale of a zero count)
        return dict(n=n, yield100=float(w.sum()), sigma100=float(np.sqrt(np.sum(w ** 2))), neff=kish(w),
                    meanW=float(w.mean()) if n else float(D['w'][iso & (D['flav'] == fl)].mean()))
    out = dict(meta=provenance(samples=sorted(set(D['sample'])), xsec=QCD_XSEC_SUMMARIES, lumi_fb=wp4Data.LUMI,
                               commonLeptonPt=NONISO_PT), table={}, tf={}, closure={}, sizing={}, perSample={})
    # simulated counts per pT-hat sample above the common lepton thresholds: does the iso/non-iso ratio vary with pT-hat?
    for sample in sorted(set(D['sample'])):
        ms = (D['sample'] == sample) & above
        out['perSample'][sample] = {c: dict(iso=int((cm & ms & iso).sum()), noniso=int((cm & ms & ~iso).sum()),
                                            isoW=float(D['w'][cm & ms & iso].sum()),
                                            nonisoW=float(D['w'][cm & ms & ~iso].sum()),
                                            meanW=float(D['w'][ms].mean()) if ms.any() else float('nan'))
                                    for c, cm in cats.items()}
        print(sample, out['perSample'][sample])
    # closure with the TF per p-hat sample (MC only: p-hat is not observable): expected isolated events per category
    out['closurePerSample'] = {}
    for cname in ('T', 'W', 'R', 'R_AK8'):
        for fl, pre in (('mu', 'Mu'), ('e', ('EM', 'bcToE'))):
            exp, obs, parts = 0.0, 0, {}
            for sample, v in out['perSample'].items():
                if not sample.endswith(pre if isinstance(pre, str) else pre):
                    continue
                pr = v['presel']
                tf = pr['isoW'] / pr['nonisoW'] if pr['nonisoW'] > 0 else 0.0
                e = tf * v[cname]['nonisoW'] / v[cname]['meanW'] if v[cname]['nonisoW'] > 0 else 0.0
                exp, obs = exp + e, obs + v[cname]['iso']
                if v[cname]['noniso'] or v[cname]['iso']:
                    parts[sample] = dict(tf=tf, expectedEvents=e, observed=v[cname]['iso'])
            from scipy import stats as st_
            out['closurePerSample']['%s/%s' % (cname, fl)] = dict(
                expectedEvents=exp, observed=obs, parts=parts,
                pLow=float(st_.poisson.cdf(obs, exp)) if exp > 0 else float('nan'),
                pHigh=float(st_.poisson.sf(obs - 1, exp)) if exp > 0 else float('nan'))
    print({k: (round(v['expectedEvents'], 2), v['observed'], round(v['pLow'], 3)) for k, v in out['closurePerSample'].items()})
    for cname, cm in cats.items():
        for fl in ('mu', 'e'):
            for q in ('all', 'minus', 'plus'):
                base = cm & (D['flav'] == fl) & ((q == 'all') | (D['charge'] == (-1 if q == 'minus' else 1)))
                out['table']['%s/%s/%s' % (cname, fl, q)] = dict(iso=summ(base & iso, fl),
                                                                 isoAbove=summ(base & iso & above, fl),
                                                                 isoBelow=summ(base & iso & ~above, fl),
                                                                 noniso=summ(base & ~iso, fl))
    # transfer factor at the preselection on the common lepton phase space, closure per category, flavour swap
    for fl in ('mu', 'e'):
        m = cats['presel'] & (D['flav'] == fl) & above
        a, b = summ(m & iso, fl), summ(m & ~iso, fl)
        tf = a['yield100'] / b['yield100'] if b['yield100'] > 0 else float('nan')
        rel = np.hypot(a['sigma100'] / a['yield100'], b['sigma100'] / b['yield100']) if b['yield100'] > 0 else float('nan')
        out['tf'][fl] = dict(tf=float(tf), relSigma=float(rel), isoN=a['n'], nonisoN=b['n'])
    for cname in ('T', 'W', 'R', 'R_AK8'):
        for fl, other in (('mu', 'e'), ('e', 'mu')):
            m = cats[cname] & (D['flav'] == fl) & above
            di, no = summ(m & iso, fl), summ(m & ~iso, fl)
            res = dict(direct=di['yield100'], directSigma=di['sigma100'], directN=di['n'],
                       directUL=ul(di['n']) * di['meanW'], nonisoN=no['n'])
            for tag, src in (('predicted', fl), ('plantedSwap', other)):
                tf, rel = out['tf'][src]['tf'], out['tf'][src]['relSigma']
                pred = tf * no['yield100']
                sig = np.sqrt((tf * no['sigma100']) ** 2 + (pred * rel) ** 2 + di['sigma100'] ** 2)
                # weighted yields with sum-of-w^2 errors; Gaussian only for a few events per side (flagged)
                res[tag] = dict(yield100=float(pred), sigma100=float(tf * no['sigma100']),
                                z=float((di['yield100'] - pred) / sig) if sig > 0 else float('nan'),
                                fewEvents=bool(min(di['n'], no['n']) < 5))
            out['closure']['%s/%s' % (cname, fl)] = res
    # sizing: per category the QCD yield known to 30% (n_eff 11.1) or bounded below 1% of the category at 95% CL
    for cname in ('T', 'W', 'R_AK8'):
        tot = ytab[cname]['total']['yield100']
        for fl in ('mu', 'e'):
            s_ = out['table']['%s/%s/all' % (cname, fl)]['iso']
            neff, y = max(s_['neff'], 0.0), s_['yield100']
            f30 = 11.1 / neff if neff > 0 else float('inf')
            # the bound: with no event, the upper limit scales as 1/scale; with events, the central value + 1.645 sigma
            # must fall below 1%, impossible when the central value is already above it
            if s_['n'] == 0:
                fUL = ul(0) * s_['meanW'] / (0.01 * tot)
            elif y < 0.01 * tot:
                fUL = (1.645 * y / (0.01 * tot - y)) ** 2 / neff
            else:
                fUL = float('inf')
            out['sizing']['%s/%s' % (cname, fl)] = dict(category100=tot, qcdIso100=y, fraction=y / tot, n=s_['n'],
                                                        neff=neff, scaleFor30pct=f30, scaleForBoundBelow1pct=fUL,
                                                        scale=min(f30, fUL))
    print(json.dumps({k: out[k] for k in ('tf', 'closure', 'sizing')}, indent=1)[:4000])
    write('qcd', out)


def plots(args):
    import matplotlib.colors as mcolors
    import matplotlib.pyplot as plt
    import anResults
    import cmsplot
    z = anResults.readArrays('wp4_cardA')
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'plots', 'wp4')
    os.makedirs(out, exist_ok=True)
    cmsplot.style()
    panels = [(c, b, w) for c, b in (('W', 'pt200-450'), ('T', 'pt200-450'), ('R_AK8', 'pt0-450')) for w in ('h', 'l')]
    for frame in ('lab', 'top'):
        fig, axs = plt.subplots(3, 2, figsize=(16, 20))
        for ax, (c, b, w) in zip(axs.ravel(), panels):
            a, s = z['map_%s_%s_%s_%s_all' % (c, b, w, frame)], z['map_%s_%s_%s_%s_sel' % (c, b, w, frame)]
            eps = s / np.where(a > 0, a, np.nan) / (s.sum() / a.sum())
            im = ax.pcolormesh(np.linspace(-1, 1, 21), np.linspace(-np.pi, np.pi, 13), eps.T, cmap='viridis',
                               norm=mcolors.Normalize(0, 2))
            fig.colorbar(im, ax=ax, label=r'$\varepsilon / \langle\varepsilon\rangle$')
            ax.set_xlabel(r'true $\cos\theta^*$ (%s W, %s frame)' % ('hadronic' if w == 'h' else 'leptonic', frame))
            ax.set_ylabel(r'true $\phi^*$')
            ax.text(0.03, 0.92, '%s, %s GeV' % (c, b[2:]), transform=ax.transAxes, color='w')
        cmsplot.figureLabel(fig, axs[0])
        cmsplot.save(fig, os.path.join(out, 'effmaps_%s' % frame))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('what', choices=['regression', 'cats', 'yields', 'cardA', 'cardB', 'migrations', 'diagnostics',
                                     'prodprep', 'prodtest', 'prodsize', 'prodcollect', 'switches', 'closurefine', 'noskim',
                                     'nullcal', 'nullcompare', 'tprime', 'qcd', 'widebkg',
                                     'plots'])
    ap.add_argument('extra', nargs='*')
    args = ap.parse_args()
    globals()[args.what](args)


if __name__ == '__main__':
    main()
