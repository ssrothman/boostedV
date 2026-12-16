"""Shared tt l+jets definitions of the Vpol_tt_semi AN scripts: hadronic-W jets joined with the event-level truth
(vpolio.ttRecords), the true harmonics of both W, and the generator-level leptonic-W reconstruction; record input, the
generator-level selection and the hard-process truth are in analysis/studies/vpol/records.py.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis).
"""
import numpy as np

import lheTruth
import vpolcommon as vc
from bvana import joint, kinematics, neutrino, spin
# records, the generator-level selection and the hard-process truth (re-exported for the scripts)
from records import (EL_PT, LUMI, MT, MU_PT, MW, PT_RANGE, WINDOW, genSelection, joinOnEvent, leptonicSide,  # noqa: F401
                     lheMap, loadAllJets, loadHP, loadLHE, loadTT, mergeAligned, p4, productionRhoHP)

SAMPLES = {'nominal': 'TTsemi', 'reseed': 'TTsemi_reseed', 'CP5-CR2': 'TTsemi_CP5CR2', 'Herwig 7': 'TTsemi_Herwig'}


def loadJets(sample, variants=True):
    """Hadronic-W jets (vc.bosonJets 'TTsemi': matched, b outside) with pT in PT_RANGE, |eta| < 2.4 (true W pT, as the
    Vpol AN), joined with the event-level truth (prefix tt_) and the estimator variants."""
    d = vc.loadSample(sample)
    if variants:
        mergeAligned(d, sample)
    t = loadTT(sample)
    k = vc.bosonJets('TTsemi', d) & (d['V_pt'] >= PT_RANGE[0]) & (d['V_pt'] < PT_RANGE[1]) & \
        (np.abs(d['V_eta']) < 2.4)
    return joinOnEvent({key: x[k] for key, x in d.items()}, t, 'tt_')


def leptonicAngles(d, method, prefix='tt_'):
    """Fermion helicity angles of the leptonic W, true ('true') or with the neutrino p_z from the W-mass constraint
    and the true neutrino p_T ('small', 'top': bvana.neutrino.choose)."""
    lep, nu, b, nuIsF = leptonicSide(d, prefix)
    if method == 'true':
        nr = nu
    else:
        pz = neutrino.choose(lep, nu[1], nu[2], method, b=b, mTop=MT, mW=MW)
        nr = neutrino.p4(nu[1], nu[2], pz)
    return spin.helicityAnglesP4(lep + nr, np.where(nuIsF, nr, lep))


def dual(theta, phi):
    """Dual functions f_a (9, n) of a W decay (pMinus = 1)."""
    return joint.dualFunctions(theta, phi, 1.0)


def productionRho(sample, sgn):
    """Spin params (9,) of the production density matrix of the hadronic W of charge sgn with pT in PT_RANGE and
    |eta| < 2.4, from all events (before any decay-dependent selection): the reference of the response reweighting."""
    t = loadTT(sample)
    k = (np.sign(t['Wh_id']) == sgn) & (t['Wh_pt'] >= PT_RANGE[0]) & (t['Wh_pt'] < PT_RANGE[1]) & \
        (np.abs(t['Wh_eta']) < 2.4)
    return spin.extract(np.arccos(t['Wh_cosTheta'][k]), t['Wh_phiStar'][k], 1.0, t['w'][k])[0]


def _hpAngles(sample, sgn, ptRange=PT_RANGE):
    """Hard-process lab helicity angles of the hadronic and the leptonic W, for all events with the hadronic W of charge
    sgn in ptRange and |eta| < 2.4 (before any selection on the decays)."""
    lhe = loadLHE(sample)
    W = lheTruth.p4(lhe, 'Wh')
    pt, eta, _, _ = kinematics.ptEtaPhiM(W)
    k = (np.sign(lhe['Wh_id']) == sgn) & (pt >= ptRange[0]) & (pt < ptRange[1]) & (np.abs(eta) < 2.4)
    th, ph = spin.helicityAnglesP4(W[:, k], lheTruth.p4(lhe, 'Wh_f')[:, k])
    tl, pl = spin.helicityAnglesP4(lheTruth.p4(lhe, 'Wl')[:, k], lheTruth.p4(lhe, 'Wl_f')[:, k])
    return th, ph, tl, pl


def productionRhoLepHP(sample, sgn):
    """Spin params (9,) of the production density matrix of the leptonic W in the events of productionRhoHP."""
    _, _, tl, pl = _hpAngles(sample, sgn)
    return spin.extract(tl, pl, 1.0)[0]


def productionJointHP(sample, sgn):
    """Theta (9, 9) of the production joint density matrix (hadronic x leptonic W) in the events of productionRhoHP."""
    th, ph, tl, pl = _hpAngles(sample, sgn)
    return joint.truthTheta(dual(th, ph), dual(tl, pl))[0]


def hpByEvent(sample, events):
    """Hard-process lab helicity angles (theta, phi) of the hadronic W for the record events `events` (vpolio event
    index), via lheTruth.join; nan where the event has no shower record."""
    lhe = loadLHE(sample)
    tt = loadTT(sample)
    iL, iT = lheTruth.join(lhe, tt)
    th, ph = spin.helicityAnglesP4(lheTruth.p4(lhe, 'Wh')[:, iL], lheTruth.p4(lhe, 'Wh_f')[:, iL])
    ev = tt['event'][iT]
    order = np.argsort(ev)
    ev, th, ph = ev[order], th[order], ph[order]
    pos = np.clip(np.searchsorted(ev, events), 0, len(ev) - 1)
    ok = ev[pos] == events
    return np.where(ok, th[pos], np.nan), np.where(ok, ph[pos], np.nan)


def _hpRho(sample, sgn):
    """Production spin params of the hadronic W of charge sgn, all pT, |eta| < 2.4, hard process."""
    th, ph, _, _ = _hpAngles(sample, sgn, (0.0, np.inf))
    return spin.extract(th, ph, 1.0)[0]
