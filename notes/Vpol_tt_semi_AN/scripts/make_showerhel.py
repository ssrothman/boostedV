"""The change of the leptonic-W helicity fractions between the hard process (level i) and the record after the Pythia
shower (level ii) for the Pythia configurations that tier 1 does not have (appendix "Generation of the top decays",
subsection on the showers): the matrix-element correction of the top decay off (noMEC) and the global recoil
(globalRecoil), against the nominal CP5 shower of the same LHE events, and the unshowered records (stageLO) as the null.
Samples: the round-4 template set TTsemi_tmpl0..9_r4 (MadEvent decay chain with pT(W_had) > 180 GeV; the decay-chain
artifact of the hard process cancels in ii - i) and its showers.

Quantities (showerHelicity.py of analysis/studies/vpol): cos theta of the charged lepton in the W rest frame against the
W direction in the top rest frame, at level (i) from the LHE record and at level (ii) from the last top and W copies and
the lepton before QED radiation; per event the estimators rho_00 = 2 - 5 c^2, F+ (wrong helicity) and 2<cos>; ii - i
paired event by event, with the per-event error and the scatter of the ten files. Events are joined exactly
(lheTruth.join, by LHE order: the r4 records carry no LHE ids). Per configuration: all events, per W charge, m_bX >= 40
GeV (the mass of top minus W at level ii), LHE pT(W_lep) > 180 GeV, and the W's first copy instead of the last (the
lepton carried back); the difference of level (ii) between a configuration and the nominal on their common LHE events
(the LHE records of the two must agree in level i, which is checked). Join checks: the share of events without hard
decay radiation (m_bX < 5.5 GeV) whose cos theta moves by more than 1e-4, for the exact join and for a join shifted by
one LHE row (the planted defect, which must fail).

Prediction (written before the run, from planning/shower_production/helicity_after_shower.md, which used the W-mass
join): nominal ii - i in rho_00 -0.00095 +- 0.00005; noMEC - nominal +0.00016 +- 0.00007; globalRecoil ii - i -0.0041;
stageLO ii - i exactly 0; first copy about 0.

Two steps:
    python3 make_showerhel.py --compute [config ...]   analysis: 40 record pairs over xrootd (about 10 s each)
    python3 make_showerhel.py                          report: macros and the table from the result (seconds)
Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>:<repo>/analysis:<repo>/analysis/studies/vpol:
<this directory>; fsspec-xrootd for the records on EOS); the report reads no records.
Inputs: analysis: <sample>_lhe.npz and <sample>_tt.npz (columns showerHelicity.TT_COLS) of the samples of CONFIGS
(records.readNpz: VPOL_RECORDS, else EOS records.EOS_DIRS); in the subsample mode (VPOL_QUICK) about one event in ten.
Report: result_showerhel.json (anResults.readResult).
Outputs: analysis: result_showerhel.json; report: numbers_showerhel.tex (prefix shh), showerhel_table.tex.
"""
import argparse
import os

import numpy as np

import anNumbers
import anResults

rec = anResults.lazyImport('records')
L = anResults.lazyImport('lheTruth')
sh = anResults.lazyImport('showerHelicity')

FILES = range(10)
CONFIGS = {'Nominal': 'TTsemi_tmpl%d_r4', 'NoMEC': 'TTsemi_tmpl%d_r4_noMEC',
           'GlobalRecoil': 'TTsemi_tmpl%d_r4_globalRecoil', 'StageLO': 'TTsemi_tmpl%d_r4_stageLO'}
LABEL = {'Nominal': 'CP5, nominal', 'NoMEC': 'matrix-element correction off', 'GlobalRecoil': 'global recoil',
         'StageLO': 'no shower'}
NAMES = ('rho_00', 'F+', '2<cos>')
MACRO = {'rho_00': 'RhoZero', 'F+': 'Fplus', '2<cos>': 'TwoCos'}
SOFT = 5.5           # GeV: m_bX below which the decay has no hard emission and cos theta must not move
MOVE = 1e-4          # |c2 - c1| counted as moved
PT_BOOST = 180.0


# ---------------------------------------------------------------- analysis step

def fileMeta(name):
    """{path, size} of a record file as read (the sha256 of 200 MB files over xrootd is not taken)."""
    u = rec.remote(name)
    if u:
        import fsspec
        import fsspec_xrootd  # noqa: F401
        fs, p = fsspec.core.url_to_fs(u)
        return dict(path=u, size=int(fs.size(p)), sha256=None)
    p = os.path.realpath(os.path.join(rec.RECORDS, name))
    return dict(path=p, size=os.path.getsize(p), sha256=None)


def readConfig(cfg):
    """Per-event columns of showerHelicity.eventColumns over the ten files of cfg, with 'file' and the LHE row 'iL';
    join checks of each file; the record files read."""
    parts, checks, files = [], [], []
    for k in FILES:
        s = CONFIGS[cfg] % k
        lhe = rec.loadLHE(s)
        tt = rec.readNpz(s + '_tt.npz', sh.TT_COLS)
        files += [fileMeta(s + '_lhe.npz'), fileMeta(s + '_tt.npz')]
        cols = sh.eventColumns(tt, lhe)
        iL, iT = L.join(lhe, tt)
        if not np.array_equal(tt['event'][iT], cols['event']):
            raise ValueError('%s: join not reproducible' % s)
        cols['iL'], cols['file'] = iL, np.full(len(iL), k)
        parts.append(cols)
        soft = cols['mbX'] < SOFT
        checks.append(dict(sample=s, ttRows=len(tt['event']), lheRows=len(lhe['weight']), joined=len(iL),
                           soft=int(soft.sum()), softMoved=int((np.abs(cols['c2'] - cols['c1'])[soft] > MOVE).sum())))
        if cfg == 'Nominal' and k == 0:
            # planted defect: each shower row paired with the LHE row of the previous joined event
            if not np.array_equal(sh.levelOneCos(lhe, iL), cols['c1']):
                raise ValueError('%s: levelOneCos does not reproduce level i' % s)
            cShift = sh.levelOneCos(lhe, np.roll(iL, 1))
            checks[-1]['shiftedSoftMoved'] = int((np.abs(cols['c2'] - cShift)[soft] > MOVE).sum())
    d = {c: np.concatenate([p[c] for p in parts]) for c in parts[0]}
    return d, checks, files


def rows(d, sel, groups):
    """showerHelicity.summary of the selection as {name: {level i, level ii, ii - i, its per-event and scatter error,
    ii - LO, i - LO}}."""
    n, out = sh.summary(d, sel, groups)
    keys = ('i', 'iErr', 'ii', 'iiErr', 'diff', 'diffErr', 'diffScat', 'iiLO', 'iiLOErr', 'iLO', 'iLOErr')
    return {'n': int(n), **{r[0]: dict(zip(keys, (float(x) for x in r[1:]))) for r in out}}


def stats(d):
    groups = d['file']
    every = np.ones(len(d['c1']), bool)
    S = {'all': rows(d, every, groups),
         'firstCopy': rows(dict(d, c2=d['cFirst']), every, groups),
         'Wplus': rows(d, ~d['wMinus'], groups), 'Wminus': rows(d, d['wMinus'], groups),
         'hard': rows(d, d['mbX'] >= 40.0, groups), 'boosted': rows(d, d['ptWl'] > PT_BOOST, groups)}
    S['hardShare'] = float((d['mbX'] >= 40.0).mean())
    return S


def against(d, nom):
    """Level (ii) of configuration d minus that of the nominal on their common LHE events (file, LHE row): per-event
    mean and error, scatter of the files; level (i) must agree."""
    key = lambda x: x['file'].astype(np.int64) * 10 ** 8 + x['iL']  # noqa: E731
    kd, kn = key(d), key(nom)
    common, a, b = np.intersect1d(kd, kn, assume_unique=True, return_indices=True)
    dc1 = float(np.abs(d['c1'][a] - nom['c1'][b]).max())
    if dc1 > 1e-9:
        raise ValueError('level (i) differs between the LHE records (%g)' % dc1)
    e, en = sh.estimators(d['c2'][a]), sh.estimators(nom['c2'][b])
    g = d['file'][a]
    out = {'n': int(len(common)), 'maxLevelOneDiff': dc1}
    for k, name in enumerate(NAMES):
        x = e[k] - en[k]
        per = np.array([x[g == u].mean() for u in np.unique(g)])
        cnt = np.array([(g == u).sum() for u in np.unique(g)])
        scat = np.sqrt(np.sum(cnt * (per - x.mean()) ** 2) / (len(per) - 1) / len(x)) if len(per) > 2 else np.nan
        out[name] = dict(diff=float(x.mean()), diffErr=float(x.std() / np.sqrt(len(x))), diffScat=float(scat))
    return out


def compute(configs):
    R = {'configs': {}, 'meta': {'script': os.path.basename(__file__), 'samples': [],
                                 'quickStride': rec.quickStride()}}
    nominal = None
    for cfg in sorted(configs, key=lambda c: c != 'Nominal'):     # the nominal first: the others are compared to it
        d, checks, files = readConfig(cfg)
        R['meta']['samples'] += files
        R['configs'][cfg] = {'stats': stats(d), 'checks': checks, 'events': int(len(d['c1']))}
        if cfg == 'Nominal':
            nominal = d
        elif nominal is not None and cfg != 'StageLO':
            R['configs'][cfg]['vsNominal'] = against(d, nominal)
        print(cfg, len(d['c1']), R['configs'][cfg]['stats']['all']['rho_00'], flush=True)
        del d
    print(anResults.writeResult('showerhel', R))


# ---------------------------------------------------------------- report step

def pm(v, e, nd=5):
    v = 0.0 if abs(v) < 0.5 * 10 ** -nd else v      # no -0.00000
    return '%+.*f \\pm %.*f' % (nd, v, nd, e)


def report():
    R = anResults.readResult('showerhel')
    C = R['configs']
    N, tab = {}, []
    put = lambda k, v: N.__setitem__('shh' + k, v)  # noqa: E731
    full = R['meta']['quickStride'] == 1
    for cfg, c in C.items():
        S = c['stats']
        put('Events' + cfg, '{:,}'.format(c['events']).replace(',', '\\,'))
        for name in NAMES:
            a = S['all'][name]
            put('%s%s' % (MACRO[name], cfg), pm(a['diff'], a['diffErr']))
            put('%s%sScat' % (MACRO[name], cfg), '%.5f' % a['diffScat'])
        for sub in ('firstCopy', 'hard', 'boosted', 'Wplus', 'Wminus'):
            a = S[sub]['rho_00']
            if S[sub]['n'] == 0:
                continue
            put('RhoZero%s%s' % (cfg, sub[0].upper() + sub[1:]), pm(a['diff'], a['diffErr'], 4 if sub == 'hard' else 5))
        put('HardShare' + cfg, '%.1f' % (100 * S['hardShare']))
        soft = sum(x['soft'] for x in c['checks'])
        moved = sum(x['softMoved'] for x in c['checks'])
        put('SoftMoved' + cfg, onePercentDigit(100 * moved / soft) if moved else '0')
        put('Joined' + cfg, '%.2f' % (100 * sum(x['joined'] for x in c['checks']) /
                                     sum(x['ttRows'] for x in c['checks'])))
        if 'vsNominal' in c:
            v = c['vsNominal']
            for name in NAMES:
                put('%s%sVsNom' % (MACRO[name], cfg), pm(v[name]['diff'], v[name]['diffErr']))
            put('RhoZero%sVsNomPull' % cfg, '%+.1f' % (v['rho_00']['diff'] / v['rho_00']['diffErr'])
                if v['rho_00']['diffErr'] > 0 else '0')
        vs = c.get('vsNominal')
        a, h = S['all'], S['hard']
        tab.append('%s & %s & $%s$ & $%s$ & $%s$ & %s & $%s$ \\\\' % (
            LABEL[cfg], '{:,}'.format(c['events']).replace(',', '\\,'), pm(a['rho_00']['diff'], a['rho_00']['diffErr']),
            pm(a['F+']['diff'], a['F+']['diffErr']), pm(a['2<cos>']['diff'], a['2<cos>']['diffErr']),
            '$%s$' % pm(vs['rho_00']['diff'], vs['rho_00']['diffErr']) if vs else '--',
            pm(h['rho_00']['diff'], h['rho_00']['diffErr'], 4) if h['n'] else '\\text{no events}'))
    nom = C['Nominal']['checks'][0]
    put('ShiftedSoftMoved', '%.0f' % (100 * nom['shiftedSoftMoved'] / nom['soft']))
    put('LevelOneLO', pm(C['Nominal']['stats']['all']['rho_00']['iLO'], C['Nominal']['stats']['all']['rho_00']['iLOErr']))
    if not full:
        put('QuickStride', '%d' % R['meta']['quickStride'])
    anNumbers.writeNumbers('numbers_showerhel.tex', N, __file__)
    anNumbers.writeTable('showerhel_table.tex', 'lrccccc',
                         'Pythia configuration & events & \\multicolumn{3}{c}{(ii) $-$ (i), all events} & '
                         '$\\rho_{00}$ (ii) $-$ nominal (ii) & $\\rho_{00}$ (ii) $-$ (i), $m_{bX}\\ge40$~GeV \\\\\n'
                         ' & & $\\rho_{00}$ & $F_+$ & $2\\langle\\cos\\theta\\rangle$ & & \\\\', tab, __file__)


def onePercentDigit(v):
    """A positive percentage to one significant digit, in fixed notation (0.3, 30)."""
    nd = max(0, -int(np.floor(np.log10(v))))
    return '%.*f' % (nd, round(v, nd))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--compute', nargs='*', default=None, metavar='CONFIG',
                    help='analysis step for these configurations (default all of CONFIGS)')
    a = ap.parse_args()
    if a.compute is None:
        report()
    else:
        compute(a.compute or list(CONFIGS))


if __name__ == '__main__':
    main()
