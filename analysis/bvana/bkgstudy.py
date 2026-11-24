"""Extra-lepton veto definitions and counting for the ZX_careful step-4 background study (ZX_careful_step4_plan.md). Arrays are padded
numpy [event][object] with a `valid` mask. Driver: analysis/bkgStudy.py.
"""
import numpy as np

from bvana.jetstudy import deltaR

PT_THRESHOLDS = [5.0, 7.0, 10.0, 15.0, 20.0]
LEVELS = [0, 1, 2, 3, 4]   # 0: no ID; muon 1 loose, 2 loose + loose PF isolation, 3 medium + iso, 4 tight + iso; electron cut-based veto/loose/medium/tight
IP_MAX_DXY, IP_MAX_DZ = 0.2, 0.5
PAIR_DR = 0.01   # DileptonSelector: a candidate within this of a selected lepton is that lepton


def vetoName(pt, level, ip):
    return 'nx_pt%g_L%d_ip%d' % (pt, level, ip)


def vetoDefinitions():
    return [(vetoName(pt, lv, ip), pt, lv, ip) for pt in PT_THRESHOLDS for lv in LEVELS for ip in (0, 1)]


def passes(c, flavour, pt, level, ip):
    """Mask [event][object] of the objects of padded collection c passing the veto definition (pt strictly above, as the PAT cuts)."""
    m = c['valid'] & (c['pt'] > pt)
    if ip:
        m &= (np.abs(c['dxy']) < IP_MAX_DXY) & (np.abs(c['dz']) < IP_MAX_DZ)
    if level == 0:
        return m
    if flavour == 'mu':
        idok = {1: c['looseId'], 2: c['looseId'], 3: c['mediumId'], 4: c['tightId']}[level].astype(bool)
        if level >= 2:
            idok = idok & (c['pfIsoId'] >= 2)
        return m & idok
    return m & (c['cutBased'] >= level)


def countExtra(c, flavour, pairEta, pairPhi, pt, level, ip):
    """Number per event of objects passing the definition and not within PAIR_DR of either selected lepton (pairEta/pairPhi [event][2])."""
    own = (deltaR(c['eta'], c['phi'], pairEta[:, 0:1], pairPhi[:, 0:1]) < PAIR_DR) | (deltaR(c['eta'], c['phi'], pairEta[:, 1:2], pairPhi[:, 1:2]) < PAIR_DR)
    return (passes(c, flavour, pt, level, ip) & ~own).sum(axis=1).astype(np.int8)
