# Powheg hvq pilot: route C of the shower production plan

Sub-agent "powheg-pilot", 2026-12-11. Input to `planning/Vpol_shower_production_plan.md` §4.2 (route C) and §3.8, and
to decision 2. Every number is marked **[M]** (measured here, how stated) or **[E]** (estimate or inference, with
the check that would settle it). Scratch: `/uscms_data/d3/srothman/vpolgen/scratch_claude/powheg/` (scripts in
`scripts/`, job outputs in `out/`, analysis outputs in `ana/`); records also on EOS
`/store/user/srothman/powheg_pilot/` (2.3 GB).

## Contents
- [Verdict](#verdict)
- [(a) Running the CMS gridpack](#a-running-the-cms-gridpack)
- [(b) Physical sense](#b-physical-sense)
- [(c) Costs, cuts and the Pythia side](#c-costs-cuts-and-the-pythia-side)
- [(d) How much NLO production matters](#d-how-much-nlo-production-matters)
- [(e) Per-event k factors for the MadGraph events](#e-per-event-k-factors-for-the-madgraph-events)
- [Batch use and reproduction](#batch-use-and-reproduction)

## Verdict
1. **Runs**: the CMS Run 3 gridpack `TTtoLNu2Q` (hvq, NNPDF3.1, hdamp 250, μ = m_T) runs as shipped outside
   CMSSW, on el9 and in the coffea container, with one environment variable; 9.5M events made [M].
2. **Physical sense**: cross section 762 pb = 0.825 × NNLO+NNLL, normal for NLO; spectra and spin correlations
   sensible [M]. **But its own top decays are not LO-exact at our precision**: ρ_wrong is +0.0025 ± 0.0002 and
   ρ₀₀ −0.0019 ± 0.0003 off LO (19M W), +0.0014 even for on-shell tops, and up to +0.04 in the off-shell tail [M];
   5× the ±0.0005 MadSpin precision of route A. Cause not isolated [E: hit-and-miss decay bound or off-shell
   treatment]; a Powheg production would need its decays redone (undecayed hvq + MadSpin, not tested).
3. **Cost**: 8.0% of events pass pT(W_had) > 180 GeV; 40 ms of worker CPU per passing event with 9 scale weights
   (the same as route A), 0.55 s with the CMS card's 884 weights [M/E]; stage 1 ≈ 50M LHE events, ≈ 45 CPU-hours.
   Born suppression gains at most ×1.8 and spreads the weights: not worth it before a shower [M].
4. **NLO matters for the spectra, little for ρ**: Powheg/MG LO shapes rise to 1.17 at pT(W_had) 300–400 GeV and
   1.26 at pT(t) 0.7–1 TeV (scale band ±3%); the boosted fraction is 10% larger. The truth ρ₀₀ of the boosted
   hadronic W (lab frame, kinematic) moves by −0.0028 ± 0.0005, Re D by −0.007, and a 2D k-factor reweighting of
   the LO events does not reproduce this [M].
5. **Per-event k factors from Powheg for MadGraph events: not possible** with Powheg's reweighting (needs
   Powheg's own events and grids); differential reweighting in 1–2 variables is the practical substitute, and (d)
   shows it misses the ρ shift. If NLO production is wanted, generate Powheg directly and redecay.

## (a) Running the CMS gridpack

**It runs outside CMSSW, on the el9 login node and in the coffea almalinux9 container, with one environment
variable [M].** Gridpack
`/cvmfs/cms-griddata.cern.ch/phys_generator/gridpacks_tarball/CommonBkg/RunIII2024Summer24/Powheg/TT/hvq_slc7_amd64_gcc10_CMSSW_12_4_8_TTtoLNu2Q_powheg-pythia8.tgz`
(589 kB; POWHEG-BOX-V2 rev 3987 of 2022-06-22, `VERSION`). It ships `pwhg_main`, the grids (`pwggrid.dat`,
`pwgubound.dat`, `pwgxgrid.dat`), `powheg.input`, the weight list `pwg-rwl.dat` and `runcmsgrid.sh`. The binary
has an RPATH into `/cvmfs/cms.cern.ch/slc7_amd64_gcc10/external/{lhapdf/6.4.0,gcc/10.2.0}` (`ldd`): no CMSSW
area, no scram, no el7/el8 container. Recipe (`scripts/run_hvq.sh`, which does what `runcmsgrid.sh` does without
the `scramv1 project`):
```
export LHAPDF_DATA_PATH=/cvmfs/cms.cern.ch/slc7_amd64_gcc10/external/lhapdf/6.4.0-68defff11ffd434c73727d03802bfb85/share/LHAPDF
mkdir run && cd run && cp -p <gridpack>/pwg*.dat .
sed -e "s#SEED#<seed>#" -e "s#NEVENTS#<n>#" <gridpack>/powheg.input > powheg.input
<gridpack>/pwhg_main            # writes pwgevents.lhe
```
`runcmsgrid.sh` additionally strips the `#new weight` lines, rewrites the `<init>` cross section from
`pwg-stat.dat` and renames ±1000021; none of that is needed outside CMSSW. A condor job (`scripts/job.sh`) unpacks
the gridpack from cvmfs, runs this, converts the LHE with the project's `lheTruth.py` and returns the record.

**Settings** (from `powheg.input`, the run log and the hvq source of the POWHEG svn, `User-Processes-V2/hvq`,
rev 4135, read for `Born.f`, `Born_phsp.f`, `ttdec.f`) [M]:

| Item | Value |
|---|---|
| process | hvq (tt̄ at NLO QCD, Frixione–Nason–Ridolfi, JHEP 09 (2007) 126, arXiv:0707.3088), 13.6 TeV |
| PDF | LHAPDF 325300 = `NNPDF31_nnlo_as_0118_mc_hessian_pdfas`, member 0; present in the CMS cvmfs LHAPDF data directory above and in `/cvmfs/sft.cern.ch/lcg/external/lhapdfsets/current/` |
| scales | μ_R = μ_F = √(p_T² + m_t²) of the top in the underlying Born (`set_fac_ren_scales`), factors 1 |
| matching | `hdamp 250` (varied 158 and 418 GeV only as separate gridpacks; no hdamp weights) |
| masses, widths | `qmass 172.5`, `tdec/twidth 1.311`, `tdec/wmass 80.4`, `tdec/wwidth 2.085`, `tdec/bmass 5.06`; decay-product masses e 0.00051, μ 0.1057, τ 1.777, u = d 0.21, s 0.35, c 1.525 GeV; `tdec/sin2cabibbo 0.051`; `tdec/elbranching 0.1083` |
| decay mode | `topdecaymode 11111` with `semileptonic 1`: exactly one W → e, μ or τ (τ undecayed in the LHE) and one W → ud̄ or cs̄ (Cabibbo-mixed) |
| spin correlations | on (`nospincorr` absent). `ttdec.f`: the decay products are generated by hit and miss on the ratio of the full tree-level amplitude of production × decay (MadEvent/HELAS amplitudes for qq̄, gg → tt̄ and, for events with the extra parton, qq̄ → tt̄g, gg → tt̄g, qg → tt̄q, with W → f f̄') to the spin-summed product, with Breit–Wigner virtualities for t and W, a massive b and massless W decay products; the hit-and-miss bound is a hard-coded 8. The fermion masses are put on afterwards by rescaling the momenta in the W rest frame (`truemasses`), which keeps every decay direction in the W frame. So the decay angles are LO in production × decay, with a massive b of 5.06 GeV |
| negative weights | kept (`IDWTUP = −4`, XWGTUP = ±σ×BR); fraction 0.40% in `pwg-stat.dat`, **0.403%** of 9.5M events [M] |
| weights in the CMS card | 884 per event, computed during generation (`rwl_file 'pwg-rwl.dat'`): 9 μ_R × μ_F (0.5, 1, 2), the NNPDF3.1 Hessian set (103 members) and αs variations, and about 30 other PDF sets. No hdamp, mass or shower weights |
| LHE line order | W⁺ before b (t, t̄, [parton], W⁺, b, W⁻, b̄, decay products): the Herwig 7.3.0 bug of b-first LHE (journal, 2026-12-11) is not triggered |

**Cross section** [M]: total (inclusive tt̄) 762.14 ± 0.27 pb (`pwg-stat.dat`); semileptonic σ × BR 334.3 pb
(`<init>`; the mean LHE weight of 9.5M events is 334.3 pb; 762.14 × 2 × 0.3249 × 0.6751 = 334.3). Against the
NNLO+NNLL prediction 924 +32 −40 pb at 13.6 TeV (CMS, JHEP 08 (2023) 204, Top++ with PDF4LHC21, m_t = 172.5 GeV)
the ratio is 0.825, the usual size of the NNLO+NNLL/NLO k factor for a scale of m_T (CMS normalises its Powheg tt̄
samples to the NNLO+NNLL value) [E: the NLO value at 13.6 TeV was not looked up separately].

**Events produced** [M]: 10k and 2k locally (tests), then on condor 19 × 500k = 9.5M events with the 9 scale
weights (`scaleonly` mode of `run_hvq.sh`: the CMS weight list cut after the scale group), plus 3 × 500k with Born
suppression (part c). All 22 jobs returned 0; records `out/nom_<i>/nom_<i>_lhe.npz` (lheTruth format, with
`rw_1001..1009`), one LHE file kept (`out/nom_0/nom_0.lhe.gz`, 500k events, 252 MB).

## (b) Physical sense

Inputs: 19 × 500k Powheg events (`out/nom_<i>/nom_<i>_lhe.npz`, all 9.5M for the decay angles, the first 5M for
spectra, spin correlations and part d, which hit the memory of a 7 GB slot with all 19); MadGraph LO comparison
`TTsemi_incl_notrunc0..4` (2M events of the decay chain without weight truncation, NNPDF2.3 LO `lhaid 247000`,
m_b 4.7 GeV; journal). Scripts `scripts/pwana.py`, `pwdiag.py`, `pwmass.py`, `pwemission.py`, all using the
project's `ttspin`, `joint`, `singleW`, `lheTruth`. Errors are statistical (signed weights).

**Event content** [M]: mean m_t 171.94 GeV, rms 6.96 (MG 2.83: Powheg's Breit–Wigner tails reach far); m_W rms
6.3 (MG 4.4); m_b 5.06. 99.99% of the events carry the POWHEG emission (pT(tt̄) > 0; median parton pT 40 GeV).
Incoming gg 68.6% (MG 87.8%; not like for like: Powheg's qg real-emission channel counts as "not gg").

**Normalised shapes, Powheg / MG LO** (5M against 2M; error statistical; "scale" is the envelope of the 9 μ_R, μ_F
weights of the Powheg shape) [M]:

| Variable, bin (GeV) | Powheg/MG | Scale envelope |
|---|---|---|
| pT(t_had) 0–50 / 100–150 / 200–250 | 0.976 / 0.989 / 1.066 (± 0.003) | ±1.3% / ±0.3% / ±1.7% |
| pT(t_had) 300–400 / 500–700 / 700–1000 | 1.139 ± 0.006 / 1.216 ± 0.021 / 1.26 ± 0.05 | ±2.6% / ±4.3% / ±5.7% |
| pT(W_had) 180–200 / 200–250 / 250–300 | 1.070 ± 0.006 / 1.082 ± 0.005 / 1.102 ± 0.009 | ±1.4% / ±1.8% / ±2.3% |
| pT(W_had) 300–400 / 500–700 | 1.171 ± 0.012 / 1.23 ± 0.05 | ±2.9% / ±4.5% |
| m_tt̄ 300–350 / 350–400 / 400–1000 | 1.84 ± 0.02 / 1.016 / 0.98–0.99 | ±2% / ±1% / ±0.5–2% |
| m_tt̄ 1300–2000 / 2000–4000 | 0.958 ± 0.010 / 0.88 ± 0.03 | ±4% / ±6% |
| \|y_tt̄\| 0–0.25 / 1–1.25 / 2–2.5 | 1.113 / 0.987 / 0.745 (± 0.003) | ±0.2% / ±0.1% / ±0.7% |

The harder top and W spectra are the known NLO effect for μ = m_T at LO in MadGraph (the LO sample's scale is
MadGraph's default) [E: the LO scale choice and the PDF (NNPDF2.3 LO against NNPDF3.1 NNLO) both enter; the
rapidity ratio, outside every scale band, is most likely the PDF; check: MG LO with lhaid 325300]. The m_tt̄ excess
below 350 GeV is the off-shell tops of Powheg's Breit–Wigner. pT(tt̄) has no LO counterpart (MadGraph LO has
pT(tt̄) = 0); its Powheg scale band reaches ±20–30% above 300 GeV.

**Spin correlations** (κ = 1 analysers: the charged lepton or the d-type quark, parton level; D = −3⟨cos φ⟩ in the
tt̄ helicity frames, C_kk = 9⟨cos θ₁ cos θ₂⟩ on the k axis) [M]:

| | Powheg (5M) | MG LO (2M) |
|---|---|---|
| D | −0.2241 ± 0.0008 | −0.2295 ± 0.0012 |
| D, m_tt̄ < 400 GeV | −0.4215 ± 0.0016 | −0.4900 ± 0.0026 |
| C_kk | −0.3112 ± 0.0013 | −0.3384 ± 0.0021 |
| C_kk, m_tt̄ < 400 GeV | −0.502 ± 0.003 | −0.602 ± 0.005 |

Spin correlations are present at the expected size (strong anticorrelation near threshold, D ≈ −0.22 inclusive);
the near-threshold dilution in Powheg is expected from the qg channel, the extra emission and the off-shell tops
migrating into m_tt̄ < 400 [E; not separated].

**W decay angles in the top frame against LO** (dual-function estimators of `joint`, both charges, measured minus
the exact LO fractions of `ttspin.wHelicityFractions` at each event's m_t, m_W, m_b; LO at the gridpack masses:
F₊ = 0.00043, F₀ = 0.69637, F₋ = 0.30320) [M, 9.5M events = 19M W]:

| Subset | share | Δρ₀₀ | Δρ_wrong | Δ(2⟨cos θ⟩) | ⟨P₄⟩ |
|---|---|---|---|---|---|
| all | 100% | −0.0019 ± 0.0003 | **+0.00244 ± 0.00015** | −0.0030 ± 0.0002 | −0.0002 (3σ) |
| hadronic W / leptonic W | 50% each | −0.0019 / −0.0019 | +0.0026 / +0.0023 | −0.0033 / −0.0027 | |
| lepton e / μ / τ | | −0.0037 / −0.0019 / −0.0009 (± 0.0008) | +0.0021 / +0.0020 / +0.0020 (± 0.0004) | | |
| W → cs̄ / W → ud̄ | | −0.0015 / −0.0023 (± 0.0006) | +0.0023 / +0.0029 (± 0.0003) | | |
| t and W within 3 GeV of their masses | 68% | −0.0015 ± 0.0004 | +0.0014 ± 0.0002 | −0.0013 ± 0.0003 | |
| t or W off shell | 32% | −0.0028 ± 0.0005 | +0.0047 ± 0.0003 | −0.0066 ± 0.0004 | |
| \|m_t − 172.5\| > 15 GeV | 3.2% | −0.013 ± 0.002 | +0.028 ± 0.001 | −0.043 ± 0.001 | −0.0022 (5σ) |
| m_t < 150.5 GeV | 1.5% | −0.010 ± 0.003 | +0.043 ± 0.001 | −0.075 ± 0.002 | |
| pT(W) > 200 GeV | 5.6% | −0.0011 ± 0.0013 | +0.0020 ± 0.0006 | −0.0029 ± 0.0010 | |
| hadronic W, pT > 200 GeV | | −0.0023 ± 0.0019 | +0.0037 ± 0.0009 | −0.0052 ± 0.0014 | |
| same, \|m_t − 172.5\| < 10 GeV, all W | | −0.0018 ± 0.0013 | +0.0015 ± 0.0007 | −0.0011 ± 0.0010 | |

In bins of m_t − 172.5 GeV (1.5M events, `pwmass.py`) Δρ_wrong is +0.040 ± 0.003 below −22 GeV, +0.014 ± 0.003 in
[−22, −10], +0.0017 ± 0.0004 in [−3, 3], and +0.016 ± 0.005 above +22 GeV [M].

Reading [M unless marked]:
- The comparison is calibrated: MadSpin decays of the project's MadGraph events agree with the same LO reference
  (ρ_wrong 0.00027 ± 0.00021 at 6M against 0.00037; journal, commit a1b3ae3), and the MadGraph decay chain is off
  by −0.0024 ± 0.0003 (this table's MG row, as in the journal). Powheg is off by the same amount with the opposite
  sign.
- For an on-shell top the W helicity fractions in the top frame do not depend on the production or the top spin
  (integrated over the W azimuth), so the +0.0014 ± 0.0002 in the on-shell core is a defect of the decay
  generation, not physics [E: theory argument]. The off-shell tail is several times larger; there the on-shell
  formula need not hold, so part of the tail may be genuine [E].
- Not the lepton or quark masses: e, μ, τ and cs̄, ud̄ agree (the 500k hint μ ≠ e is gone at 19M).
- Candidate causes [E]: the hit-and-miss of `ttdec.f` with its hard-coded bound 8 is violated in 1.3 per 100
  events (each violation clips the weight of a large-ratio configuration), and the Breit–Wigner sampling of the
  virtualities. Settling check: hvq with `topdecaymode 00000` decayed by MadSpin, against the same LO reference
  (about one condor hour); or a hvq rebuild with a larger bound (out of the brief).
- Relevance: the deviation is 5 times the ±0.0005 per-charge precision the plan expects from MadSpin at 6M (§4.2),
  and in the boosted hadronic W it is +0.0037 ± 0.0009 on ρ_wrong. **Route C's own decays should not be the
  reference for ρ at that precision**; an undecayed hvq sample redecayed with MadSpin would be [E].

## (c) Costs, cuts and the Pythia side

**CPU per LHE event** [M]:

| Where | Weights | Time per event | How measured |
|---|---|---|---|
| login node (el9) | none | 0.76 ms | 10k events, 7.6 s |
| login node | 9 scale weights | 1.4 ms | 2k events, 2.8 s |
| login node | the CMS card's 884 weights | 44 ms, plus 10 s start-up | 1k events (54 s) against 100 (15 s) |
| condor workers, coffea container | 9 scale weights | median 3.15 ms (3.0–4.8 ms over 19 jobs) | 19 jobs × 500k; `time` of `pwhg_main` |
| condor workers | conversion to the lheTruth record | 0.13 ms | 63 s per 500k |

Memory: `pwhg_main` 32 MB; the conversion 886 MB per 500k events (condor log). Size: 2.1 kB per event of LHE
without weights, 31 kB with the 884 weights; 0.50 kB gzipped with the 9 scale weights; 214 B in the lheTruth record.
Integration grid with the CMS settings (`ncall1 50000 × 5`, `ncall2 500000 × 5`, `nubound 500000`): 9 min on a
worker (file times in the job). Top-decay hit and miss: 6.7 trials per event, and 1.3 upper-bound violations per
100 events (122 558 in 9.5M, `pwgcounters.dat`).

**Boosted fraction** (signed weights) [M]: pT(W_had) > 180 GeV: 8.00 ± 0.01% (9.5M events); > 200 GeV: 5.50%;
> 300 GeV: 1.01%. MadGraph LO (2M decay-chain events): 7.29%, 4.93%, 0.88%. Among the events with
pT(W_had) > 180 GeV the negative weights cost 4% of the statistics (Kish N_eff/N = 0.964).

**Generation cuts and enhancements of hvq** (source of hvq rev 4135 and `Docs/GenerationCut.pdf` of POWHEG-BOX-V2):
- `bornktmin`: **not implemented in hvq** (its `Born_phsp.f` never reads it; the generic code only parses it).
  Measured: with `bornktmin 400` the top-pT spectrum is unchanged (3k events: mean p_T 123.9 GeV against 122.8;
  1.3 ± 0.2% above 400 GeV against 0.84 ± 0.09%) [M].
- `bornsuppfact X`: the underlying Born is sampled with F = (m_T²/(m_T² + X²))³, m_T of the Born top
  (`born_suppression` in `Born.f`; p_T(t) = p_T(t̄) at Born level), and each event carries 1/F in XWGTUP, so the
  mean weight stays σ (`GenerationCut.pdf`). `ptsupp` is the deprecated predecessor (the binary warns). The grids
  must be remade: the stored grid and upper bounds belong to the unsuppressed integrand (`pwg-stat.dat` then
  holds σ × F); measured cost 9 min of one core per grid, once per setting.
- Measured on 500k events each (new grid per setting, 9 scale weights; mean weight 334.5, 335.1, 334.8 pb against
  334.3: normalisation preserved; the cross section above 180 GeV agrees to 0.6%) [M]:

| Option | events passing pT(W_had) > 180 | N_eff(passing) per generated event | N_eff/N among passing events | CPU per effective passing event (worker) | negative weights |
|---|---|---|---|---|---|
| CMS grid, no suppression | 8.07% | 0.078 | 0.964 | 40 ms | 0.40% |
| `bornsuppfact 250` | 20.2% | 0.140 | 0.692 | 23 ms | 0.72% |
| `bornsuppfact 400` | 30.1% | 0.131 | 0.435 | 24 ms | 1.05% |
| `bornsuppfact 600` | 40.5% | 0.105 | 0.259 | 30 ms | 1.61% |

  The suppression at most doubles the effective yield per generated event (at X ≈ 250 GeV) and spreads the weights
  of the passing events (Kish 0.69 to 0.26). Since every showered event costs the same, and the shower variations
  cost about 15 s per passing event summed over the tier-1 samples (plan §6: 48 Pythia at 25 ms, 5 Vincia at
  335 ms, 30 Herwig at 290–600 ms) against 0.04 s for its generation, **the recommended set-up is the CMS grid without suppression, with
  the filter pT(W_had) > 180 GeV on the LHE before the shower**: N_eff/N = 0.96 per showered event, against 0.69
  with the best suppression [E: from the measured efficiencies and the shower costs of §4.1].
- Cost of stage 1 of the plan (4M passing events) [E from the measured numbers]: 50M LHE events, 44 CPU-hours on
  the workers with the 9 scale weights (plus 2 h of conversion), 2 GB of gzipped LHE if only the passing events are
  kept; 24M passing events: 300M LHE events, 260 CPU-hours. With the CMS card's full weight list (44 ms per event)
  it would be 14 times more; computing the PDF weights afterwards on the filtered events with Powheg's own
  reweighting (`compute_rwgt 1`, which reads the `#rwgt` line each event carries) avoids that [E: not tried].
  Route A was estimated at 40 ms per passing event in §4.2; route C costs the same on the workers, 18 ms at
  login-node speed.

**The Pythia side** [M where stated]:
- CMS settings (`Pythia8PowhegEmissionVetoSettings_cfi`, CMSSW_14_0_9, and the `powhegEmissionVeto2p` hadroniser
  used for tt̄): `POWHEG:veto = 1`, `POWHEG:pTdef = 1`, `POWHEG:emitted = 0`, `POWHEG:pTemt = 0`,
  `POWHEG:pThard = 0`, `POWHEG:vetoCount = 100`, `SpaceShower:pTmaxMatch = 2`, `TimeShower:pTmaxMatch = 2`,
  `POWHEG:nFinal = 2`, `TimeShower:mMaxGamma = 1.0` (the release's file; CMS's Run 3 tt̄ samples set 4.0 in their
  processParameters, `pythia_vincia.md` A16, and so does the shower production's nominal), with the `PowhegHooks` user hook (`Pythia8Plugins/PowhegHooks.h`
  of LCG_109 Pythia 8.317).
- Ran: `scripts/pwhgshower.cc` (CP5 core, LCG_109) on 500 hvq events: no aborts with `nFinal = 2` (so Pythia's
  process record ends with t, t̄ and the parton, as the strict count requires) or `−1`; p_T,hard = SCALUP in every
  event (`pThard = 0`); 1.30 vetoed ISR and 0.08 vetoed FSR emissions per event, identical for both `nFinal`
  values (they differ only for `pThard` 1, 2 and the MPI veto, which CMS does not use) [M].
- The hook vetoes only emissions of the hard system: `doVetoFSREmission` and `doVetoISREmission` return at once for
  `iSys != 0`, and each resonance decay is its own parton system. So the top- and W-decay showers of hvq events are
  untouched by the veto and are generated as for our LO events, which also carry their decays in the LHE [M: source].
  Recoil (`recoilToColoured`, `recoilStrategyRF`, `weightRF`) and the matrix-element correction of t → bWg act in
  those systems in the same way. Check of the latter: the rate of hard gluon emissions off the b in the resonance
  decays (z > 0.2) rises when `TimeShower:MEcorrections = off` by a factor 1.108 ± 0.018 on hvq events (with the
  veto) and 1.083 ± 0.017 on MadGraph LO events (10k events each, `scripts/decayfsr.cc`): the correction acts on
  both, by the same amount within 1σ [M].
- What differs from the LO events at the shower: the hardest production emission is in the LHE (all but 0.001% of
  hvq events carry one), ISR and FSR off the hard system start at the kinematic limit with the veto above SCALUP
  instead of Pythia's own dampening (`SpaceShower:pTdampMatch` etc. of §3.3 lose their meaning), and hdamp is the
  matching variation (only as separate, unpaired samples: gridpacks for 158 and 418 GeV exist). The b mass of the
  LHE (5.06 GeV) is not Pythia's (4.8 GeV); whether `LesHouches:setQuarkMass` reshuffles it is not checked [E].
- Herwig: the POWHEG veto has to be set up separately there (the plan's `HardEmission POWHEG` card has never run).
- Vincia: `PowhegHooks` handles `PartonShowers:model = 2` (the status codes of Vincia emissions are coded in the
  hook) [M: source], not run.

## (d) How much NLO production matters

**Quantity**: the truth density matrix of the hadronic W in the lab-based helicity frame the analysis uses, computed
kinematically: the exact LO top-frame density (at each event's masses) rotated with the event's t and W momenta
(`singleW.loTheta` with `ttspin.rotation`). It contains no decay-generator effect, so the decay bias of (b) does
not enter; it does contain the mass inputs (m_b 5.06 against 4.7 GeV, wider m_t), which shift the LO top-frame
ρ₀₀ by −0.0016 inclusive (0.69575 against 0.69731) [M]. Charge-symmetrised (the odd parameters Δ, Re S flip sign
for W⁻). MadGraph LO is reweighted to Powheg in 2D histograms of (pT(W_had), |y(W_had)|) or (pT(t_had), m_tt̄),
as a per-event k factor would do. 5M Powheg against 2M MadGraph events [M]:

| pT(W_had) (GeV) | MG LO ρ₀₀ | reweighted − MG, (pT, \|y\|) of W / (pT(t), m_tt̄) | Powheg − MG | MG Re D | reweighted − MG | Powheg − MG |
|---|---|---|---|---|---|---|
| 200–300 | 0.5691 | 0.0000 / −0.0004 | **−0.0028 ± 0.0005** | 0.0890 | −0.0023 / 0.0000 | **−0.0074 ± 0.0008** |
| 300–450 | 0.5892 | −0.0003 / +0.0028 | −0.0027 ± 0.0010 | 0.0578 | −0.0013 / +0.0013 | −0.0006 ± 0.0018 |
| 450–700 | 0.6043 | −0.0007 / +0.0002 | −0.0029 ± 0.0025 | 0.0397 | −0.0004 / −0.0036 | −0.0039 ± 0.0049 |
| 700–1000 | 0.6208 | +0.0005 / +0.0042 | −0.0095 ± 0.0091 | 0.0136 | −0.0033 / +0.0027 | +0.010 ± 0.017 |
| > 200 | 0.5729 | +0.0002 / +0.0001 | **−0.0026 ± 0.0004** | 0.0832 | −0.0025 / +0.0001 | **−0.0066 ± 0.0007** |

Also, above 200 GeV, Powheg − MG: Δ +0.0015 ± 0.0002, Re S −0.0019 ± 0.0003, Re ρ₊₋ +0.0010 ± 0.0002 [M].

Reading:
- NLO production changes the boosted hadronic W's truth ρ₀₀ by −0.0026 ± 0.0004 and Re D by −0.007 (relative 8%)
  [M]; of the ρ₀₀ shift, up to about half can come from the different mass inputs [E: the inclusive top-frame
  offset is −0.0016 and the lab-frame ρ₀₀ responds to it less than one to one; check: the same comparison with
  LO fractions at fixed masses].
- A 2D k-factor reweighting of the LO events in either pair of variables moves these by at most 0.0004 in
  ρ₀₀ (0.0028 in one sparse bin) and does not reproduce the Powheg shift [M]: the effect is in the correlation of
  the W direction with the top and the extra emission, not in the spectra.
- What a hard-process comparison cannot judge (needs a shower) [E]: the POWHEG emission lands inside ΔR < 0.8 of
  the boosted hadronic W with pT > 10 GeV in 2.5% of the events with pT(W_had) > 200 GeV (1.0% with pT > 50 GeV;
  `pwemission.py`, 5541 events) [M]; whether that differs from Pythia's own ISR in the LO events, and how it moves
  the jet mass, the W-tagging efficiency and the reconstructed angles, is a shower-level question. Likewise the
  effect of the POWHEG veto on the radiation pattern near the W jet, and hdamp (only as separate gridpacks).
- Relative to the shower-model shifts already measured (plan §4.4: CR2 −0.031 ± 0.012, recoil-to-top
  −0.016 ± 0.004) the truth-level NLO shift of 0.003 is small; relative to a MadSpin-level reference precision
  (±0.0005) it is not.

## (e) Per-event k factors for the MadGraph events

- **Powheg's own reweighting cannot be applied to external events.** It recomputes, for an event that Powheg
  generated, the B̄ (or remnant) weight with changed parameters, from the information Powheg stored with the event
  (`#rwgt` line: event type, flavour structure and random-number state to regenerate the same phase-space point;
  `storeinfo_rwgt 1`), the importance-sampling grids of the original run and the same `foldcsi/foldy/foldphi`; the
  Born phase space must not depend on what is varied, and the radiation is not regenerated (POWHEG-BOX-V2 paper
  draft, `Docs/V2-paper.pdf` §8 "The reweighting feature", and `Docs/README.LesHouchesReweighting`). A MadGraph
  event has none of that information, and an LO event has no Powheg radiation variables.
- What would be needed for a true per-event NLO factor is B̄(Φ_B)/B(Φ_B) at the MadGraph event's Born kinematics,
  i.e. the NLO cross section differential in the Born variables, integrated over the radiation at fixed Φ_B; the
  POWHEG BOX computes B̄ only at points it samples itself, so this would be new code [E]. It would still not give the
  hardest emission, which changes pT(tt̄) and adds the jet that can overlap the W jet.
- **Standard practice**: differential k factors in one or two variables, as CMS's top-p_T reweighting of Powheg to
  NNLO. Part (d) does this for our observable. **Recommendation**: if NLO production is wanted, generate Powheg
  directly (it is cheaper per boosted event than the LO routes, part c); if not, the LO samples with a 2D
  reweighting in (pT(t_had), m_tt̄) capture the kinematic part, as (d) shows.

## Batch use and reproduction

LPC condor, coffea container (`+ApptainerImage`), 1 core each [M, `condor/logs/`]:

| Cluster (schedd) | What | Jobs | CPU |
|---|---|---|---|
| 86807747 | pilot, 500k events with scale weights; output inspected before the rest | 1 | 0.5 h |
| 86807791, 86807802 | 18 × 500k nominal, 3 × 500k `bornsuppfact` 250/400/600 (new grid each) | 21 | 11.4 h |
| 31347198 (lpcschedd5) | analysis; held at the 7 GB memory limit, removed (31347192 before it never matched a slot, removed) | 1 | 0.1 h |
| 31347267 (lpcschedd5) | analysis with less memory; pwana and pwdiag finished (outputs read from the running job), the binned-mass step then ended the job without its output tarball | 1 | 0.1 h |

Total about **12.1 CPU-hours** of the 40 allowed; local runs of seconds to a minute (tests, the binned-mass table on
1.5M events, `pwemission.py` on 100k). EOS: 24 records, 2.3 GB, `/store/user/srothman/powheg_pilot/` (group quota
was at 97% before). Outputs: `ana/pwana_live.txt`, `ana/pwdiag_live.txt`; condor files in `condor/`.

Reproduce: `scripts/run_hvq.sh` (GP, WD, N, SEED, EXTRA, WMODE as in its header) or `condor/nominal.jdl` with
`scripts/job.sh`; analysis `scripts/ana.sh` (PYTHONPATH = `analysis`, `analysis/studies/vpol`, `scripts`). The
scripts are scratch tools, not project code; if route C is chosen, `pwana.perEvent` and the 2D reweighting belong in
`analysis/studies/vpol` with tests.
