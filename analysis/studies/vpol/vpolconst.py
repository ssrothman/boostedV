"""Constants of the Vpol studies that need no import: the record locations and the conventions the note scripts share.
records.py re-exports them (records.LUMI etc.); the report steps of the note scripts and the submitters (system python3)
import this module instead, so that they load no record code.

Environment: any python3.
"""
RECORDS_NFS = '/uscms_data/d3/srothman/vpolgen/records'
# xrootd directories of the records on EOS, searched in this order (the group area holds the shower productions)
EOS_RECORD_DIRS = ['root://cmseos.fnal.gov//store/user/srothman/vpolrecords',
                   'root://cmseos.fnal.gov//store/group/lpcpfnano/srothman/boostedV/vpolrecords']

LUMI = 100.0                  # fb^-1: projections are quoted per 100 fb^-1 (statistical sigma scales as 1/sqrt(L))
MT = 172.5                    # top mass of the simulation (MadGraph sm param card)
MW = 80.399                   # W mass of the MadGraph sm param card
PT_RANGE = (200.0, 450.0)     # hadronic-W pT range of the measurement
PT_BINS = [200, 300, 450, 700, 1000]   # GeV: lower edges of the pT bins of the truth tables (the last bin is open)
WINDOW = (65.0, 105.0)        # soft-drop mass window
MU_PT, EL_PT = 27.0, 33.0     # offline lepton thresholds of the detector-level selection (Wmunu, Wenu channels)
NOMINAL_4M = ['TTsemi_tmpl%d_r4' % k for k in range(10)]   # the 4M-event set; variations share its LHE events
EVEN_EST = ('P2', 'cos2phi', 'sin2phi', 'sDcos', 'sDsin', 'D_cos', 'D_sin')   # column order of the even estimators
THETA_TEX = ['$\\rho_{00}$', '$\\Re\\rho_{+-}$', '$\\Im\\rho_{+-}$', '$\\Re D$', '$\\Im D$', '$\\Delta$', '$\\Re S$',
             '$\\Im S$']      # LaTeX labels of polar.THETA
# hadronic-W charge: sign, label, macro suffix, colour
CHARGES = ((1, '$W^+$', 'Plus', '#3f90da'), (-1, '$W^-$', 'Minus', '#bd1f01'))


def ptBinLabel(lo, hi):
    """LaTeX label of the pT bin [lo, hi); hi infinite for the open last bin."""
    return '%d--%d' % (lo, hi) if hi != float('inf') else '$>%d$' % lo
