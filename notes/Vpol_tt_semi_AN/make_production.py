"""The shower production of tier 1 (planning/Vpol_shower_production_plan.md 3.1 and 4; planning/shower_production/
pilot_lhe.md and pilot_shower.md), as the note quotes it:
(a) the samples: configuration, events, cross section after the generation filter, N_eff/N = (sum w)^2 / (N sum w^2)
    of the LHE event weights of the showered events, CPU-hours of the shower jobs and of the merge, merged record size;
(b) the hard process: vibegraph with SMEFTsim topU3l_MwScheme at the SM point (with the EFT hypotheses and the
    scale and PDF weights per event, counted from the record columns), four LHE samples (boosted with the
    pT(W_had) > 180 GeV filter, resolved without it, E1 at C_tG = 1, E3 at C_tW = 1): events, sigma, N_eff/N,
    generation CPU-hours;
(c) the per-chunk checks of the stored EFT, PDF and scale weights against their recomputation;
(d) the stopping rule of plan 4.5 on the boosted and resolved 4M samples, the parts of its item 5 on the boosted
    sample (singleW.pooled and singleW.chi2; all chunks and the two halves), and the Legendre l = 3..8 null of the W
    decays (the fixed test on 12 samples and the 4M samples);
(e) the hard-process join by id against the earlier W-mass join;
(f) the soft-side rates (decay angle moved by the shower beyond 1e-4 on sides with m_bX^2 - m_b^2 < 8.2 GeV^2);
(g) the LHE events that Herwig passed over (LHE rows minus showered events; the jobs' own counts of events passed
    over and of event time limits, the rest being events lost in aborts);
(h) the CPU totals of tier 1;
(i) the Pythia and Herwig versions of the LCG view that the shower jobs sourced.

Two steps:
    python3 make_production.py --compute   analysis: collects the production outputs (about a minute, local; reads
                                           metadata, the column names of the LHE records and two columns per merged
                                           record over xrootd; starts the jobs' LCG view once for Herwig's version)
    python3 make_production.py             report: tables and macros from the result (seconds)
Environment: mambaforge dev (PYTHONPATH=<repo>:<repo>/analysis:<repo>/analysis/studies/vpol:<this directory>;
fsspec-xrootd for the EOS reads; /cvmfs for the LCG view of the shower jobs); the report reads no records.
Inputs: analysis: the merged records' <sample>_meta.json, <sample>_tt.npz (column weight), <sample>_lhe.npz (column
lheChunk and the column names) in records.EOS_DIRS, and the listing of the group vpolrecords directory; under
$VPOL_INPUTS (default vpolinputs, the durable copies of vpolinputs/MANIFEST.md):
prod_lhe/read4m/{results.json,cross4m.json,out/vg*_summary.json,out/vg*_rule.json},
prod_lhe/weights/*/vg*_weights_*.jsonl, prod_lhe/review_lhe_fix/legendre/report.json,
prod_lhe/join/{ka_4M.json,survey_final.jsonl}, prod_shower/condor/s2check/s2_t1P<k>.jsonl,
prod_shower/condor/merge_<sample>/merge.log, step1_read/results/report_files.json, and the condor_history of the
shower jobs writer/shower/hist/hist_<sample>.txt (ClusterId ProcId JobStatus ExitCode RemoteUserCpu RemoteSysCpu
...; writer/shower/history.sh), prod_lhe/read4m/out/vgBoostedP_singleW.npz (singleW.py sums of the 4M boosted LHE,
for the parts of item 5), prod_lhe/review_lhe_fix/physics/boosted_summary.json (the 100 500-event pilot),
prod_shower/condor/<sample>/job.sh (the LCG view of the shower jobs: the Pythia and Herwig versions) and
prod_shower/condor/<sample>/*.out of the Herwig samples and t1P4 (the jobs' counts of LHE events passed over and of
event time limits). Report: result_production.json (anResults.readResult: env VPOL_RESULTS, else anResults.RESULTS).
Outputs: analysis: result_production.json (anResults.writeResult; contents in compute()); report:
numbers_production.tex, prod_table_samples.tex, prod_table_lhe.tex, prod_table_herwig.tex.
"""
import argparse
import glob
import hashlib
import json
import os
import re
import subprocess

import numpy as np

import anNumbers
import anResults

rec = anResults.lazyImport('records')
singleW = anResults.lazyImport('singleW')

SCR = os.environ.get('VPOL_INPUTS', '/uscms_data/d3/srothman/vpolgen/vpolinputs')
GROUP_RECORDS = '/store/group/lpcpfnano/srothman/boostedV/vpolrecords'
LHE_TAGS = {'boosted': 'vgBoostedP', 'resolved': 'vgResolvedP', 'E1': 'vgE1P', 'E3': 'vgE3P'}
# sample, LHE sample, configuration in words (plan 3.1)
CONFIG = {'P0': 'nominal: Pythia 8.317, CP5, recoil to top, shower weights',
          'P1': 'reseed of P0 (no weights)', 'P2': 'recoil to $b$ (CMS default)', 'P3': 'recoil to $W$',
          'P4': 'CR1 (QCD-inspired reconnection)', 'P5': 'CR2 (gluon move)', 'P6': 'early resonance decays',
          'P7': 'CP5 up', 'P8': 'CP5 down', 'H0': 'Herwig 7.3, angular ordered', 'H1': 'Herwig 7.3, dipole',
          'H0r': 'reseed of H0 on 100 chunks'}
SAMPLES = ([('t1%s' % k, 'boosted', CONFIG[k]) for k in ['P%d' % i for i in range(9)] + ['H0', 'H1', 'H0r']] +
           [('t1r%s' % k, 'resolved', CONFIG[k]) for k in ['P%d' % i for i in range(9)] + ['H0', 'H1']] +
           [('t1E1', 'E1', '$C_{tG} = 1$, P0 shower'), ('t1E3', 'E3', '$C_{tW} = 1$, P0 shower'),
            ('qqSO_P0', 'qq', '$q\\bar q$ only, $C_{Qj}^{(1,1)} = 1$, octet flow, P0 shower'),
            ('qqSS_P0', 'qq', '$q\\bar q$ only, $C_{Qj}^{(1,1)} = 1$, singlet flow, P0 shower')])
HERWIG = ['t1H0', 't1H1', 't1H0r', 't1rH0', 't1rH1']

# Numbers without a machine-readable output: names, pilot rates whose outputs were not kept, and the projections of
# the plan (predictions). Source line after each.
MARKDOWN = {
    'generator': 'vibegraph', 'model': 'SMEFTsim topU3l\\_MwScheme',     # plan 3.1 (Vpol_shower_production_plan.md:186)
    # soft sides with |dcos| > 1e-4: the eight Pythia pilots (pilot_shower.md:648), H0 on production chunks 0-2 with and
    # without the hard MEC (pilot_shower.md:180-182; S soft_outliers.py, output not kept)
    'softPilot': 0.18, 'softHzeroPilot': [26, 2937], 'softHzeroNoHardMEC': [0, 3043],
    # projected CPU-h: tier 1 (pilot_shower.md:23, 577), Herwig boosted (pilot_shower.md:829), resolved + E3
    # (pilot_shower.md:1801)
    'projTierOne': [2480.0, 3100.0], 'projHerwigBoosted': 1430.0, 'projResolvedEThree': 2131.0,
}
# Herwig and t1P4 samples whose job logs are read for the losses the records do not separate
LOSS_SAMPLES = ['t1H0', 't1H0r', 't1H1', 't1rH0', 't1rH1', 't1P4']


# ---------------------------------------------------------------------------------------------------- analysis step
def local(path, files):
    with open(path, 'rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
    files.append({'path': path, 'bytes': os.path.getsize(path), 'sha256': digest})
    return path


def readJson(path, files):
    with open(local(path, files)) as f:
        return json.load(f)


def lheSide(files):
    """The four 4M LHE samples: summaries, the 4M checks, the weight checks, the stopping rule, the Legendre test."""
    out = {'summary': {}, 'weights': {}, 'rule': {}}
    for key, tag in LHE_TAGS.items():
        s = readJson('%s/prod_lhe/read4m/out/%s_summary.json' % (SCR, tag), files)
        n = s['normalisation']
        out['summary'][key] = {'events': s['events'], 'files': s['files'], 'sigma_pb': n['sigma_pb'],
                               'sigma_err_pb': n['sigma_err_pb'], 'sigma_stat_err_pb': n['sigma_stat_err_pb'],
                               'neff_over_n': s['neff_over_n'], 'pass_fraction': n['pass_fraction'],
                               'cpu_h': s['cost']['total_cpu_h'], 'largest_copy_group': s['largest_copy_group']}
    R = readJson(SCR + '/prod_lhe/read4m/results.json', files)
    out['readback'] = R['readback']
    out['legendre4M'] = {k: R['%s legendre' % t] for k, t in LHE_TAGS.items()}
    out['checks4M'] = {k: v for k, v in R.items() if isinstance(v, dict) and 'pull' in v}
    for k in ('boosted', 'resolved'):
        out['rule'][k] = readJson('%s/prod_lhe/read4m/out/%s_rule.json' % (SCR, LHE_TAGS[k]), files)
        out['rule'][k]['itemFive'] = R['%s rule item 5' % LHE_TAGS[k]]
    out['itemFive'] = itemFiveParts(files)
    p = readJson(SCR + '/prod_lhe/review_lhe_fix/physics/boosted_summary.json', files)
    out['pilot'] = {'events': p['events'], 'sigma_pb': p['normalisation']['sigma_pb'],
                    'sigma_err_pb': p['normalisation']['sigma_err_pb'], 'neff_over_n': p['neff_over_n']}
    out['cross'] = readJson(SCR + '/prod_lhe/read4m/cross4m.json', files)
    out['legendre'] = readJson(SCR + '/prod_lhe/review_lhe_fix/legendre/report.json', files)
    # weight checks: per LHE sample and check kind, chunks and the largest deviation
    wdir = SCR + '/prod_lhe/weights'
    for d in sorted(os.listdir(wdir)):
        tag = d.split('_')[0]
        for fn in sorted(os.listdir(os.path.join(wdir, d))):
            if not fn.endswith('.jsonl'):
                continue
            with open(local(os.path.join(wdir, d, fn), files)) as f:
                for line in f:
                    r = json.loads(line)
                    w = out['weights'].setdefault(tag, {}).setdefault(r['check'], {'chunks': [], 'worst': 0.0,
                                                                                    'above': 0})
                    w['chunks'].append(r['chunk'])
                    w['worst'] = max(w['worst'], r['out']['worst'])
                    w['above'] += r['out'].get('hypotheses_above_1e-6', 0) or 0
    for tag in out['weights']:
        for w in out['weights'][tag].values():
            w['nChunks'] = len(set(w['chunks']))
            w['chunks'] = sorted(set(w['chunks']))
    return out


def itemFiveParts(files):
    """Parts of the 'selected' statistic of rule item 5 (singleW.ruleChi2) on the boosted 4M LHE, per-event covariance:
    {'all', 'halfA', 'halfB'} -> chunks, parts {name: [chi2, dof, p]}, and for 'all' the pulls (measured - LO over the
    per-event error) of the hadronic W's 8 parameters, the leptonic rho_00 and Delta, and the Legendre moments."""
    I = singleW.IDX
    names = sorted(I, key=I.get)
    out = {}
    with np.load(local(SCR + '/prod_lhe/read4m/out/vgBoostedP_singleW.npz', files)) as sums:
        chunks = sorted({k.split('|')[0] for k in sums.files if '|' in k and not k.endswith('dupkey')},
                        key=lambda x: int(x.rsplit('_', 1)[1]))
        for label, sel in (('all', chunks), ('halfA', chunks[:len(chunks) // 2]), ('halfB', chunks[len(chunks) // 2:])):
            _, v, lo, _, cov, _, _ = singleW.pooled(sums, sel, 'role')
            x = v - lo
            lep = np.array([8 + I['rho_00'], 8 + I['Delta']])
            leg = np.arange(16, len(x))
            parts = {'hadronic': np.arange(8), 'offdiag': np.array([i for i in range(8) if i not in lep - 8]),
                     'leptonic': lep, 'legendre': leg, 'selected': np.r_[np.arange(8), lep, leg]}
            r = {'chunks': len(sel),
                 'parts': {k: list(singleW.chi2(x[i], cov[np.ix_(i, i)])) for k, i in parts.items()}}
            # the index set must be the library's definition of the statistic
            lib = singleW.ruleChi2(sums, sel)['selected']
            if not np.isclose(lib[0], r['parts']['selected'][0], rtol=1e-12) or lib[1] != r['parts']['selected'][1]:
                raise ValueError('item 5: selected %s against singleW.ruleChi2 %s' % (r['parts']['selected'], lib))
            if label == 'all':
                e = np.sqrt(np.diag(cov))
                r['pulls'] = {'hadronic': {n: float(x[I[n]] / e[I[n]]) for n in names},
                              'leptonic': {n: float(x[8 + I[n]] / e[8 + I[n]]) for n in ('rho_00', 'Delta')},
                              'legendre': [float(x[i] / e[i]) for i in leg]}
            out[label] = r
    return out


def eosSide():
    """Per merged sample: meta, sha256 of the meta, the record files and their bytes, N_eff/N of the tt weights, LHE
    rows of the lhe record."""
    import fsspec
    import fsspec_xrootd  # noqa: F401
    fs = fsspec.filesystem('root', hostid='cmseos.fnal.gov')
    listing = {e['name'].rsplit('/', 1)[-1]: e['size'] for e in fs.ls(GROUP_RECORDS, detail=True)}
    out, inputs = {}, []
    for s, _, _ in SAMPLES:
        with fs.open(GROUP_RECORDS + '/' + s + '_meta.json', 'rb') as f:
            raw = f.read()
        meta = json.loads(raw)
        mine = {n: b for n, b in listing.items() if n.startswith(s + '_')}
        w = rec.readNpz(s + '_tt.npz', ['event', 'weight'])['weight'].astype(np.float64)
        nLhe = len(rec.readNpz(s + '_lhe.npz', ['lheChunk'])['lheChunk'])
        rw = [c for c in rec.npzColumns(s + '_lhe.npz') if c.startswith('rw_')]
        # MadGraph-style numeric ids are the scale and PDF weights; named ones the EFT hypotheses
        syst = sum(bool(re.fullmatch(r'rw_\d+', c)) for c in rw)
        out[s] = {'meta': {k: v for k, v in meta.items() if k not in ('sourceTars', 'psWeightNames')},
                  'psWeights': len(meta.get('psWeightNames', [])), 'files': mine, 'bytes': int(sum(mine.values())),
                  'ttRows': len(w), 'neffOverN': float(w.sum() ** 2 / (w ** 2).sum() / len(w)), 'lheRows': nLhe,
                  'lheWeights': {'syst': syst, 'eft': len(rw) - syst - ('rw_sm' in rw), 'sm': 'rw_sm' in rw}}
        inputs.append({'path': 'root://cmseos.fnal.gov/%s/%s_meta.json' % (GROUP_RECORDS, s), 'bytes': len(raw),
                       'sha256': hashlib.sha256(raw).hexdigest()})
        for kind in ('tt', 'lhe'):
            n = '%s_%s.npz' % (s, kind)
            inputs.append({'path': 'root://cmseos.fnal.gov/%s/%s' % (GROUP_RECORDS, n), 'bytes': listing.get(n),
                           'sha256': None, 'columns': ['weight'] if kind == 'tt' else ['lheChunk']})
    return out, inputs


SEGMENT = re.compile(r'wrote (\d+) events to seg_\d+\.root \((?:\d+ failures, \d+ filtered, )?(\d+) LHE events passed '
                     r'over\)')
LIMIT = re.compile(r'^.*(?:event time limit exceeded|no event within the time limit).*$', re.M)


def showerLogs(files):
    """Per sample of LOSS_SAMPLES, from the stdout of its shower jobs: segments, events written, LHE events passed over
    (the shower readers' counts) and the distinct event-time-limit messages."""
    out = {}
    for s in LOSS_SAMPLES:
        fs = sorted(glob.glob('%s/prod_shower/condor/%s/*.out' % (SCR, s)))
        if not fs:
            raise FileNotFoundError('no job stdout for %s' % s)
        h, n, segs, wrote, passed, limits = hashlib.sha256(), 0, 0, 0, 0, set()
        for fn in fs:
            with open(fn, 'rb') as f:
                raw = f.read()
            h.update(os.path.basename(fn).encode() + b'\0' + raw)
            n += len(raw)
            text = raw.decode('utf-8', 'replace')
            for m in SEGMENT.finditer(text):
                segs, wrote, passed = segs + 1, wrote + int(m.group(1)), passed + int(m.group(2))
            # a job's stdout can repeat a log it printed: count each message once per job
            limits |= {(fn, m.group(0).strip()) for m in LIMIT.finditer(text)}
        files.append({'path': '%s/prod_shower/condor/%s/*.out' % (SCR, s), 'files': len(fs), 'bytes': n,
                      'sha256': h.hexdigest(), 'note': 'sha256 over (name, NUL, content) of the sorted files'})
        out[s] = {'jobs': len(fs), 'segments': segs, 'wrote': wrote, 'passedOver': passed, 'timeLimits': len(limits)}
    return out


def generators(files):
    """The LCG view that every shower job sourced (its job.sh), and the Pythia and Herwig versions in it."""
    views = {}
    for s, _, _ in SAMPLES:
        with open(local('%s/prod_shower/condor/%s/job.sh' % (SCR, s), files)) as f:
            views[s] = re.search(r'^source (\S+)/setup\.sh', f.read(), re.M).group(1)
    if len(set(views.values())) != 1:
        raise ValueError('shower jobs in different LCG views: %s' % views)
    view = views[SAMPLES[0][0]]
    with open(view + '/include/Pythia8/Pythia.h') as f:
        pythia = re.search(r'^#define PYTHIA_VERSION (\S+)', f.read(), re.M).group(1)
    run = subprocess.run(['env', '-i', 'HOME=' + os.environ.get('HOME', '/tmp'), 'bash', '-c',
                          'source %s/setup.sh >/dev/null 2>&1; Herwig --version' % view],
                         capture_output=True, text=True, check=True)
    herwig = re.search(r'^Herwig (\S+)', run.stdout, re.M).group(1)
    return {'view': view, 'pythia': pythia, 'herwig': herwig, 'herwigBinary': os.path.realpath(view + '/bin/Herwig')}


TERM = re.compile(r'^005 \([^\n]*\n[^\n]*\n\s*Usr (\d+) (\d+):(\d+):(\d+), Sys (\d+) (\d+):(\d+):(\d+)\s+-\s+Run Remote Usage',
                  re.M)


def cpuOfLog(path):
    """Remote user + system CPU (s) of the terminated jobs of a condor user log."""
    with open(path, 'rb') as f:
        text = f.read().replace(b'\0', b'').decode('utf-8', 'replace')
    tot = 0
    for m in TERM.finditer(text):
        g = [int(x) for x in m.groups()]
        tot += g[0] * 86400 + g[1] * 3600 + g[2] * 60 + g[3] + g[4] * 86400 + g[5] * 3600 + g[6] * 60 + g[7]
    return tot


def cost(files):
    """Per sample: shower jobs from condor_history (completed: user + sys CPU, wall; removed runs apart), merge CPU."""
    out = {}
    for s, _, _ in SAMPLES:
        with open(local('%s/writer/shower/hist/hist_%s.txt' % (SCR, s), files)) as f:
            rows = [line.split() for line in f if line.strip()]
        done = [r for r in rows if r[2] == '4']
        rem = [r for r in rows if r[2] != '4']
        cpu = lambda rr: sum(float(r[4]) + float(r[5]) for r in rr) / 3600  # noqa: E731
        m = '%s/prod_shower/condor/merge_%s/merge.log' % (SCR, s)
        out[s] = {'jobs': len(done), 'exit0': sum(r[3] == '0' for r in done), 'cpu_h': cpu(done),
                  'removed': len(rem), 'removed_cpu_h': cpu(rem),
                  'wall_h': sum(float(r[6]) for r in done) / 3600,
                  'merge_cpu_h': cpuOfLog(local(m, files)) / 3600 if os.path.exists(m) else None}
    return out


def soft(files):
    out = {'pythia': {}}
    for k in range(9):
        o = n = 0
        with open(local('%s/prod_shower/condor/s2check/s2_t1P%d.jsonl' % (SCR, k), files)) as f:
            for line in f:
                r = json.loads(line)
                if 'error' in r:
                    continue
                for side, v in r['soft'].items():
                    n += v[0]
                    o += v[1]
        out['pythia']['t1P%d' % k] = [o, n]
    rf = readJson(SCR + '/step1_read/results/report_files.json', files)
    out['herwig'] = {s: rf['soft'][s] for s in ('t1H0', 't1H0r')}
    return out


def join(files):
    ka = readJson(SCR + '/prod_lhe/join/ka_4M.json', files)
    rows = []
    with open(local(SCR + '/prod_lhe/join/survey_final.jsonl', files)) as f:
        for line in f:
            r = json.loads(line)
            if 'legacyKept' in r and r.get('tt') == r.get('lhe') == 400000:
                rows.append({k: r[k] for k in ('sample', 'tt', 'lhe', 'legacyKept', 'legacyKeptPeak')})
    return {'fourM': ka, 'templates400k': rows}


def compute():
    """Top level: meta; lhe (summaries, readback, 4M checks, weight checks, rule, item-5 parts, pilot, cross,
    Legendre); eos (per merged sample); cost (per sample); soft; join; logs (shower job counts of the losses);
    generators (LCG view and versions); markdown (constants)."""
    files = []
    eos, eosInputs = eosSide()
    R = {'lhe': lheSide(files), 'eos': eos, 'cost': cost(files), 'soft': soft(files), 'join': join(files),
         'logs': showerLogs(files), 'generators': generators(files), 'samples': [list(x) for x in SAMPLES],
         'markdown': MARKDOWN}
    # the jobs' counts must add up to the merged records of the Herwig samples; a segment ended by the event time limit
    # prints no count, so there they can only fall short
    for s, x in R['logs'].items():
        n = eos[s]['meta']['nEvents']
        if s.startswith(('t1H', 't1rH')) and (x['wrote'] > n or (x['wrote'] < n and not x['timeLimits'])):
            raise ValueError('%s: the jobs wrote %d events, the merged record has %d' % (s, x['wrote'],
                                                                                       eos[s]['meta']['nEvents']))
    syst = {eos[s]['lheWeights']['syst'] for s, lhe, _ in SAMPLES if lhe in ('boosted', 'resolved')}
    if len(syst) != 1:
        raise ValueError('scale and PDF weights differ between the samples: %s' % syst)
    R['meta'] = {'script': os.path.basename(__file__), 'samples': files + eosInputs, 'quickStride': rec.quickStride()}
    return R


# ------------------------------------------------------------------------------------------------------ report step
def thousands(n):
    return '{:,}'.format(int(n)).replace(',', '\\,')


def report(R):
    N = {}
    full = R['meta']['quickStride'] == 1
    noTT = lambda s: E[s]['meta']['nEvents'] - E[s]['ttRows'] if full else -1  # noqa: E731
    md = R['markdown']
    L, E, C = R['lhe'], R['eos'], R['cost']

    def put(name, text):
        N['prod' + name] = text

    # (a) samples
    rows, group = [], None
    for s, lhe, cfg in R['samples']:
        if lhe != group:
            group = lhe
            rows.append('\\midrule\n\\multicolumn{7}{l}{%s} \\\\' % {
                'boosted': 'boosted LHE ($p_T(W_\\mathrm{had}) > 180$~GeV)', 'resolved': 'resolved LHE (no filter)',
                'E1': 'dedicated EFT samples', 'E3': None, 'qq': 'colour-singlet pair ($q\\bar q$ events)'}[lhe])
            if rows[-1].endswith('{None} \\\\'):
                rows.pop()
        e, c = E[s], C[s]
        rows.append('%s & %s & %s & %.4f & %.3f & %.1f & %.2f \\\\' % (
            s.replace('_', '\\_'), cfg, thousands(e['meta']['nEvents']), e['meta']['sigma_pb'], e['neffOverN'],
            c['cpu_h'], e['bytes'] / 1e9))
    rows[0] = rows[0].replace('\\midrule\n', '')
    anNumbers.writeTable('prod_table_samples.tex', 'llrcccc', 'Sample & configuration & events & $\\sigma$ [pb] & '
                         '$N_\\mathrm{eff}/N$ & CPU-h & records [GB] \\\\', rows, __file__, resize=True)
    # (b) hard process
    rows = []
    for k, tex in (('boosted', 'boosted'), ('resolved', 'resolved'), ('E1', 'E1 ($C_{tG}=1$)'), ('E3', 'E3 ($C_{tW}=1$)')):
        s = L['summary'][k]
        leg = L['legendre4M'][k]
        rows.append('%s & %d & %s & $%.4f \\pm %.4f$ & %.3f & %.0f & %.1f/%d \\\\' % (
            tex, s['files'], thousands(s['events']), s['sigma_pb'], s['sigma_err_pb'], s['neff_over_n'], s['cpu_h'],
            leg['chi2'], leg['dof']))
    anNumbers.writeTable('prod_table_lhe.tex', 'lrrcccc', 'LHE sample & chunks & events & $\\sigma$ [pb] & '
                         '$N_\\mathrm{eff}/N$ & CPU-h & Legendre $\\chi^2$/dof \\\\', rows, __file__)
    for k, mac in (('boosted', 'Boosted'), ('resolved', 'Resolved'), ('E1', 'Eone'), ('E3', 'Ethree')):
        s = L['summary'][k]
        put(mac + 'Events', thousands(s['events']))
        put(mac + 'Sigma', '%.4f' % s['sigma_pb'] if s['sigma_pb'] < 100 else '%.2f' % s['sigma_pb'])
        put(mac + 'SigmaErr', '%.3f' % s['sigma_err_pb'])
        put(mac + 'Neff', '%.3f' % s['neff_over_n'])
        put(mac + 'Chunks', '%d' % s['files'])
        put(mac + 'LheCpu', '%.0f' % s['cpu_h'])
        put(mac + 'PassFraction', '%.2f' % s['pass_fraction'])
    put('EthreeSigmaThree', '%.3f' % L['summary']['E3']['sigma_pb'])
    put('Generator', md['generator'])
    put('Model', md['model'])
    put('SystWeights', '%d' % E['t1P0']['lheWeights']['syst'])
    put('PilotSigma', '%.3f' % L['pilot']['sigma_pb'])
    put('PilotSigmaErr', '%.3f' % L['pilot']['sigma_err_pb'])
    put('LheCpuTotal', '%.0f' % sum(s['cpu_h'] for s in L['summary'].values()))
    for key, mac in (('vgE1P rate ratio (ctGRe_p1)', 'EoneRate'), ('vgE3P rate ratio (ctWRe_p1)', 'EthreeRate'),
                     ('vgBoostedP rho00 (both W) vs LO', 'BoostedRho'), ('vgResolvedP rho00 (both W) vs LO', 'ResolvedRho')):
        x = L['checks4M'][key]
        put(mac, '%.4f' % x['value'] if 'rate' in key else '%.5f' % x['value'])
        put(mac + 'Err', '%.4f' % x['error'] if 'rate' in key else '%.5f' % x['error'])
        put(mac + 'Pull', '%+.1f' % x['pull'])
    # (c) weight checks
    worst = {t: max(w['worst'] for w in v.values()) for t, v in L['weights'].items()}
    eft = max(v['eft']['worst'] for v in L['weights'].values())
    syst = max(v['syst']['worst'] for v in L['weights'].values() if 'syst' in v)
    put('WeightWorst', '\\ensuremath{%.1f\\times10^{-8}}' % (max(worst.values()) / 1e-8))
    put('WeightWorstMant', '%.1f' % (max(worst.values()) / 1e-8))
    put('WeightWorstEftMant', '%.1f' % (eft / 1e-8))
    put('WeightWorstSystMant', '%.1f' % (syst / 1e-8))
    for t, mac in (('vgBoostedP', 'Boosted'), ('vgResolvedP', 'Resolved'), ('vgE1P', 'Eone'), ('vgE3P', 'Ethree')):
        put('WeightWorst%sMant' % mac, '%.1f' % (worst[t] / 1e-8))
        put('WeightChunks%s' % mac, '%d' % L['weights'][t]['eft']['nChunks'])
    put('WeightChunksAll', '%d' % sum(v['eft']['nChunks'] for v in L['weights'].values()))
    put('WeightAbove', '%d' % sum(v['eft']['above'] for v in L['weights'].values()))
    put('WeightLimit', '\\ensuremath{10^{-6}}')
    # read-back of the LHE files by Pythia
    put('ReadbackFiles', '%d' % len(L['readback']))
    put('ReadbackPass', '%d' % sum(bool(r['pass']) for r in L['readback']))
    # (d) stopping rule and Legendre
    for k, mac in (('boosted', 'Boosted'), ('resolved', 'Resolved')):
        r = L['rule'][k]
        for t in ('T', 'CP'):
            x = r['totals'][t]
            put('Rule%s%s' % (mac, t), '%.1f' % x['chi2'])
            put('Rule%s%sDof' % (mac, t), '%d' % x['dof'])
            put('Rule%s%sThreshold' % (mac, t), '%.1f' % x['threshold'])
        put('Rule%sRowP' % mac, '%.2f' % min(x['p'] for x in r['rows'].values()))
        put('Rule%sSmP' % mac, '%.3f' % min(x['p'] for x in r['sm']))
        put('Rule%sAlarms' % mac, '%d' % sum(len(v) for v in r['alarm'].values()))
        for m in re.finditer(r'(\w+) ([\d.]+)/(\d+) \(p ([\d.]+)\)', r['itemFive']):
            put('Rule%sItemFive%s' % (mac, m.group(1).capitalize()), '%s/%s' % (m.group(2), m.group(3)))
            put('Rule%sItemFive%sP' % (mac, m.group(1).capitalize()), '%.3f' % float(m.group(4)))
        put('Rule%sFalseAlarm' % mac, '%.1f' % (100 * r['false_alarm']['sample_bound']))
    cv = L['cross']['vectors']
    put('RuleCrossVectors', '%d' % len(cv))
    put('RuleCrossMinP', '%.3f' % min(x['p'] for x in cv.values()))
    put('RuleCrossChiMin', '%.1f' % min(x['chi2'] for x in cv.values()))
    put('RuleCrossChiMax', '%.1f' % max(x['chi2'] for x in cv.values()))
    put('RuleCrossAlarms', '%d' % len(L['cross']['alarm']))
    # the rows of the rule: T and CP nulls, SM symmetry tests (the same definition in both samples)
    rr = L['rule']['boosted']
    for k in ('boosted', 'resolved'):
        if sorted(L['rule'][k]['rows']) != sorted(rr['rows']) or len(L['rule'][k]['sm']) != len(rr['sm']):
            raise ValueError('the stopping rule has different rows in the boosted and resolved samples')
    put('RuleTRows', '%d' % sum(k.startswith('T ') for k in rr['rows']))
    put('RuleCPRows', '%d' % sum(k.startswith('CP ') for k in rr['rows']))
    put('RuleRows', '%d' % len(rr['rows']))
    put('RuleSmTests', '%d' % len(rr['sm']))
    # parts of item 5 on the boosted sample
    I5 = L['itemFive']
    for part, mac in (('hadronic', 'Hadronic'), ('offdiag', 'Offdiag'), ('leptonic', 'Leptonic'),
                      ('legendre', 'Legendre')):
        x = I5['all']['parts'][part]
        put('RuleItemFive%s' % mac, '%.1f/%d' % (x[0], x[1]))
        put('RuleItemFive%sP' % mac, '%.3f' % x[2])
    # the halves of the chunks (the rule's first step after an alarm); all chunks: RuleBoostedItemFiveSelected
    for part, mac in (('hadronic', 'Hadronic'), ('selected', 'Selected')):
        for h, hm in (('halfA', 'HalfA'), ('halfB', 'HalfB')):
            put('RuleItemFive%s%s' % (mac, hm), '%.1f/%d' % tuple(I5[h]['parts'][part][:2]))
    pulls = I5['all']['pulls']['hadronic']
    for par, mac in (('rho_00', 'RhoZero'), ('Re_rho_pm', 'ReRhoPM'), ('Im_rho_pm', 'ImRhoPM'), ('Re_D', 'ReD'),
                     ('Im_D', 'ImD'), ('Delta', 'Delta'), ('Re_S', 'ReS'), ('Im_S', 'ImS')):
        put('RuleItemFiveHadronic%sPull' % mac, '%+.1f' % pulls[par])
    put('RuleItemFiveHadronicMaxPull', '%.1f' % max(abs(v) for v in pulls.values()))
    put('RuleItemFiveChunks', '%d' % I5['all']['chunks'])
    put('PythiaVersion', R['generators']['pythia'])
    put('HerwigVersion', R['generators']['herwig'])
    put('PilotNeff', '%.3f' % L['pilot']['neff_over_n'])
    put('PilotEvents', thousands(L['pilot']['events']))
    put('SoftPilot', '%.2f' % md['softPilot'])
    put('SoftHzeroPilot', '%d/%d' % tuple(md['softHzeroPilot']))
    put('SoftHzeroNoMEC', '%d/%d' % tuple(md['softHzeroNoHardMEC']))
    put('CpuProjTierOneLow', '%.0f' % md['projTierOne'][0])
    put('CpuProjTierOneHigh', '%.0f' % md['projTierOne'][1])
    put('CpuProjHerwigBoosted', '%.0f' % md['projHerwigBoosted'])
    # Herwig losses by the jobs' counts; the rest of the LHE rows not showered are aborts (and trailing passes)
    LOG = R['logs']
    lost = lambda s: E[s]['lheRows'] - E[s]['meta']['nEvents'] - LOG[s]['passedOver']  # noqa: E731
    put('SkipResHonePassed', '%d' % LOG['t1rH1']['passedOver'])
    put('SkipResHoneAborts', '%d' % lost('t1rH1'))
    put('SkipResHzeroPassed', '%d' % LOG['t1rH0']['passedOver'])
    put('SkipPfour', '%d' % LOG['t1P4']['timeLimits'])
    lg = L['legendre']
    put('LegendreChi', '%.1f' % lg['test']['chi2'])
    put('LegendreDof', '%d' % lg['test']['dof'])
    put('LegendreP', '%.2f' % lg['test']['p'])
    put('LegendreSamples', '%d' % len(lg['samples']))
    put('LegendreEvents', '%.2f' % (sum(s['records']['events'] for s in lg['samples'].values()) / 1e6))
    put('LegendrePlantChi', '%.1f' % lg['planted']['p4_reweight']['chi2'])
    put('LegendrePlantP', anNumbers.power10(lg['planted']['p4_reweight']['p']))
    put('LegendreBootRatio', '%.3f' % lg['boot_over_analytic']['mean'])
    for k, mac in (('boosted', 'Boosted'), ('resolved', 'Resolved'), ('E1', 'Eone'), ('E3', 'Ethree')):
        x = L['legendre4M'][k]
        put('Legendre%sChi' % mac, '%.1f' % x['chi2'])
        put('Legendre%sP' % mac, '%.2f' % x['p'])
    # (e) join
    J = R['join']
    t400 = J['templates400k']
    put('JoinLossMin', '%.1f' % (100 * (1 - max(r['legacyKept'] for r in t400))))
    put('JoinLossMax', '%.1f' % (100 * (1 - min(r['legacyKept'] for r in t400))))
    put('JoinLossPeakMin', '%.1f' % (100 * (1 - max(r['legacyKeptPeak'] for r in t400))))
    put('JoinLossPeakMax', '%.1f' % (100 * (1 - min(r['legacyKeptPeak'] for r in t400))))
    put('JoinTemplateSets', '%d' % len(t400))
    k4 = J['fourM']
    put('JoinLossFourM', '%.0f' % (100 * (1 - k4['t1P1']['legacyKeptShare'])))
    put('JoinKeptFourM', '%.1f' % (100 * k4['t1P1']['legacyKeptShare']))
    put('JoinPairedPone', thousands(k4['t1P1']['paired']))
    put('JoinPairedHzero', thousands(k4['t1H0']['paired']))
    put('JoinMaxMassDiff', anNumbers.power10(max(v['maxMassDiff'] for v in k4.values())))
    # (f) soft sides
    py = R['soft']['pythia']
    o, n = sum(v[0] for v in py.values()), sum(v[1] for v in py.values())
    put('SoftPythia', '%.3f' % (100 * o / n))
    put('SoftPythiaErr', '%.3f' % (100 * np.sqrt(o) / n))
    put('SoftPythiaAbove', thousands(o))
    put('SoftPythiaSides', thousands(n))
    h0 = R['soft']['herwig']['t1H0']['hadronic']
    put('SoftHzero', '%.2f' % (100 * h0['rate']))
    put('SoftHzeroErr', '%.2f' % (100 * h0['error']))
    put('SoftCriterion', '2')
    # (g) Herwig: LHE events not showered
    rows = []
    for s in HERWIG:
        e = E[s]
        miss = e['lheRows'] - e['meta']['nEvents']
        rows.append('%s & %s & %s & %d & %.1f & %s \\\\' % (s, thousands(e['lheRows']), thousands(e['meta']['nEvents']),
                                                            miss, 1e4 * miss / e['lheRows'],
                                                            thousands(noTT(s)) if full else '--'))
        put('Skipped%s' % s.replace('t1r', 'Res').replace('t1', '').replace('H0r', 'Hzeror').replace('H0', 'Hzero')
            .replace('H1', 'Hone'), '%d' % miss)
    anNumbers.writeTable('prod_table_herwig.tex', 'lrrrcr', 'Sample & LHE events & showered & not showered & per '
                         '$10^4$ & without $t\\bar t$ row \\\\', rows, __file__)
    put('SkipHonePassed', '%d' % LOG['t1H1']['passedOver'])
    put('SkipHoneAborts', '%d' % lost('t1H1'))
    put('SkipHoneNoTT', '%d' % noTT('t1H1'))
    put('SkipPfourRecords', '%d' % (E['t1P4']['lheRows'] - E['t1P4']['meta']['nEvents']))
    put('SkipResHoneNoTT', '%d' % noTT('t1rH1'))
    # (h) cost
    boosted = [s for s, l, _ in R['samples'] if l == 'boosted']
    pythiaB = [s for s in boosted if s.startswith('t1P')]
    herwigB = [s for s in boosted if s.startswith('t1H')]
    rest = [s for s, l, _ in R['samples'] if l in ('resolved', 'E1', 'E3')]
    tot = lambda ss: sum(C[s]['cpu_h'] for s in ss)  # noqa: E731
    put('CpuPythiaBoosted', '%.0f' % tot(pythiaB))
    put('CpuHerwigBoosted', '%.0f' % tot(herwigB))
    put('CpuResolvedE', '%.0f' % tot(rest))
    put('CpuResolvedPythia', '%.0f' % tot([s for s in rest if s.startswith('t1rP')]))
    put('CpuResolvedHerwig', '%.0f' % tot([s for s in rest if s.startswith('t1rH')]))
    put('CpuEoneEthree', '%.0f' % tot(['t1E1', 't1E3']))
    put('CpuQq', '%.0f' % tot(['qqSO_P0', 'qqSS_P0']))
    allS = [s for s, _, _ in R['samples']]
    put('CpuShower', '%.0f' % tot(allS))
    put('CpuRemoved', '%.1f' % sum(C[s]['removed_cpu_h'] for s in allS))
    put('CpuMerge', '%.1f' % sum(C[s]['merge_cpu_h'] or 0 for s in allS))
    put('CpuLhe', '%.0f' % sum(s['cpu_h'] for s in L['summary'].values()))
    put('CpuTierOne', '%.0f' % (tot(allS) + sum(C[s]['merge_cpu_h'] or 0 for s in allS)))
    put('CpuAll', '%.0f' % (tot(allS) + sum(C[s]['merge_cpu_h'] or 0 for s in allS) +
                            sum(s['cpu_h'] for s in L['summary'].values())))
    put('CpuProjResolvedE', '%.0f' % md['projResolvedEThree'])
    put('JobsShower', thousands(sum(C[s]['jobs'] for s in allS)))
    put('JobsExitZero', thousands(sum(C[s]['exit0'] for s in allS)))
    put('JobsRemoved', '%d' % sum(C[s]['removed'] for s in allS))
    put('RecordsBoostedGB', '%.1f' % (sum(E[s]['bytes'] for s in boosted + ['qqSO_P0', 'qqSS_P0']) / 1e9))
    put('RecordsRestGB', '%.1f' % (sum(E[s]['bytes'] for s in rest) / 1e9))
    put('RecordsTotalGB', '%.0f' % (sum(E[s]['bytes'] for s in allS) / 1e9))
    for s in ('t1P0', 't1P1', 't1H0', 't1H1', 't1rH1'):
        mac = s.replace('t1r', 'Res').replace('t1', '').replace('P0', 'Pzero').replace('P1', 'Pone') \
            .replace('H0', 'Hzero').replace('H1', 'Hone')
        put('Cpu%s' % mac, '%.0f' % C[s]['cpu_h'])
    anNumbers.writeNumbers('numbers_production.tex', N, __file__)
    return N


def main():
    ap = argparse.ArgumentParser(description='analysis step with --compute, else the report step')
    ap.add_argument('--compute', action='store_true', help='collect the production outputs into result_production.json')
    a = ap.parse_args()
    if a.compute:
        print('wrote ' + anResults.writeResult('production', compute()))
        return
    R = anResults.readResult('production')
    print('read %s: %s' % (anResults.location('result_production.json'),
                           {k: v for k, v in R['meta'].items() if k != 'samples'}))
    report(R)


if __name__ == '__main__':
    main()
