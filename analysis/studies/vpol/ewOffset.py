"""Electroweak tt (qq -> gamma*/Z -> tt) contribution to make_top's laboratory rho_00 offset, to first order in the
EW share (planning/mg8_control.md, *Results*; vibegraph_checks.md section 7, check 3):
    delta = offset(all) - offset(QCD only) = A + B over make_top's bins b (offset weights omega_b), with
    A = sum_b omega_b f_b (D_EW,b - D_b) / sum omega   (the EW events at the parent's fractions F),
    B = - sum_b omega_b g_b . (F - F_QCD) / sum omega, F_QCD = (F - f F_EW) / (1 - f),
f_b the EW share of bin b, D_EW,b the EW component's truth - prediction at F, D_b the parent's, f and F_EW the EW share
and the top-frame fractions (F+, F0, F-) of the inclusive hadronic W+, and g_b = d pred_b / dF (make_top.predictLab is
linear in F). Errors: those of D_EW,b and f_b (A), of F_EW (covariance) and f (B)."""
import numpy as np


def decompose(rows, F, FEW, CEW, f, fErr=0.0):
    """delta = A + B and its parts. rows: per bin dicts with omega, f, fErr, DEW, DEWerr, Db, g (3,); F the parent's
    fractions, FEW and CEW the EW fractions and their 3x3 covariance, f and fErr the inclusive W+ EW share. Returns
    A, A_err, B, B_err, delta, delta_err, F_QCD and per bin predShift = pred_b(F) - pred_b(F_QCD)."""
    F, FEW, CEW = np.asarray(F, float), np.asarray(FEW, float), np.asarray(CEW, float)
    dF = f * (FEW - F) / (1 - f)                      # F - F_QCD
    dFdf = (FEW - F) / (1 - f) ** 2                   # d(F - F_QCD)/df
    wsum = sum(r['omega'] for r in rows)
    A = sum(r['omega'] * r['f'] * (r['DEW'] - r['Db']) for r in rows) / wsum
    A2 = sum((r['omega'] * r['f'] * r['DEWerr']) ** 2 + (r['omega'] * (r['DEW'] - r['Db']) * r['fErr']) ** 2
             for r in rows)
    G = sum(r['omega'] * np.asarray(r['g'], float) for r in rows) / wsum
    B = -float(G @ dF)
    gradF = G * f / (1 - f)                           # |dB/dF_EW|
    Berr = float(np.hypot(np.sqrt(gradF @ CEW @ gradF), (G @ dFdf) * fErr))
    Aerr = float(np.sqrt(A2) / wsum)
    return dict(A=float(A), A_err=Aerr, B=B, B_err=Berr, delta=float(A + B), delta_err=float(np.hypot(Aerr, Berr)),
                F_QCD=(F - dF).tolist(), predShift=[float(np.asarray(r['g'], float) @ dF) for r in rows])
