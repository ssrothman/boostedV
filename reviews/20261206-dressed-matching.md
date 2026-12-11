Verdict (re-review): 1 item open (4, NANO.md documentation; no code issue). Items 1, 2, 3 and 5 are resolved. Earlier verdict: changes requested, 1 major and 4 minor findings. The unwrapping, the Ptr index alignment, the none-mode identity and the SF/extension matching are correct. At the first review, the `triggerMatched` column still matched the dressed direction by dR (item 1).

What I verified and found correct (no action):
- Types: with dressing, `<name>` is a `CandPtrSelector` over `<name>Dressed` (`std::vector<reco::CompositePtrCandidate>`, daughter 0 = `ptrAt` into `<name>Undressed`, a PAT copy of `correctedMuons`/the electron input). `View<Candidate>::ptrAt` on the selector output gives a Ptr into `<name>Dressed`, and dereferencing it gives the `CompositePtrCandidate`. With `none`, the collections are PAT selectors (`pat::Muon/Electron/Photon`, not composites), so `evsel::undressed` returns the candidate itself. Extension and SF tables exist only at reco (`eventSelection_cff.py:452-455`), so Rivet `GenJet` leptons (also composites) never reach `undressed`.
- Alignment and unwrapping, rechecked with my own FWLite script (`/tmp/rv_dm/cone_check.py`) on `new_{cone,fsr}_numEvent1000{,_edm}.root`. For every `Zmumu/Wmunu/Zee/Wenu` row, `leptonPtrs[i]` dereferences to the p4 of NANO row i, and its daughter 0 has pt = `undressedPt`. fsr: 764 rows, 31 with photons, 0 misaligned, 0 bad. cone: 764 rows, 45 with photons, 0 misaligned, 0 bad.
- `check_match.py` reruns to `{'rows': 1677, 'dressedRows': 70, 'bad': 0, 'changedVsBase': 0, 'sfCompared': 216, 'sfBad': 0}`. It is not vacuous: 70 rows are dressed, it requires a unique source (`len(src) != 1` counts as bad), and the SF comparison tests the SF producer against the `none` run, independently of the extension producer. It cannot discriminate the old bug in this sample: the fsr NANO is identical to the pre-change one. The pick event covers that case: the pre-change build fails with `term id (nominal, pt 1.3988 ...)`, and the post-change build gives `WmunuLeptons` `undressedPt` 43.246 and `WmunuMuonSF_nominal` 1.0265, equal to the `none` run.
- Mutations M1–M6 in `mut/results.txt` were built and run, each caught by the stated test. `runtests.log`: 17/17 pass.
- Cone mode, tight vs veto dressing: a muon in both `tightMuonsDressed` and `vetoMuonsDressed` has the same dressed p4 in all 466 cases (`/tmp/rv_dm/overlap.py`). So the dR < 0.01 overlap removal is not broken by collection-dependent photon assignment in this sample. Nothing to report.

## 1. `triggerMatched` still matches the dressed direction; in the motivating event it is wrong and contradicts the trigger SF
`plugins/ObjectExtensionTableProducer.cc:127` calls `triggerMatched(event, cands)` with the dressed candidates. The HLT muon object follows the bare muon, and a FSR photon can move the dressed direction by more than `triggerMatchDeltaR` = 0.1. The JOURNAL entry records this as "unchanged" but gives no reason. It is the remaining dR match of a dressed lepton to a reconstructed object.

Evidence: the original failing event, DY PTLL-600 1:34879:142895998, outputs `new_pick_fsr.root` and `new_pick_none.root`.

| | `WmunuLeptons` eta, phi | `triggerMatched` |
|---|---|---|
| fsr | 1.52457, 3.14094 | False |
| none | 1.69524, −3.05617 | True |

The two directions are ΔR = 0.191 apart (Δη 0.171, Δφ 0.086). In the same fsr event, `WmunuMuonSF_trig_*` differs from nominal (`trig_systUp` 1.02728 vs nominal 1.02653): `MuonSFProducer` applies the trigger SF to this muon, because it trigger-matches the matched bare muon. The same NANO therefore says both "trigger-matched" (SF) and "not trigger-matched" (column) for one muon. Frequency in the 1000-event fsr sample: 1 of 31 dressed rows has ΔR(dressed, bare) > 0.1 (`cone_check.py`, `dR_gt01`). No flip occurred among the rows comparable with `none`.

Fix (no new parameter; `none` output unchanged because `undressed` is the identity there): run `triggerMatched` on `evsel::undressed(c)` instead of `c`. Add a dressed-lepton test in `test_objectext.cc` with a trigger object at the bare direction and a photon that moves the dressed direction more than `triggerMatchDeltaR` away. The existing dressed case is only 0.058 from the bare direction, inside 0.1, so it would not discriminate. Assert `triggerMatched` is true for that row. Also update the README and NANO.md text for the column.

> Reviewer: resolved. Item 1 is fixed: `triggerMatched` now runs on `evsel::undressed` (`ObjectExtensionTableProducer.cc:165-170`). The new test puts the dressed direction 0.19 from the bare muon and the HLT object either at the bare position (expects 1) or at the dressed position (expects 0); M7 (`mut/results2.txt`) fails both checks. The pick event (`v2_pick_fsr.root`) now has `WmunuLeptons_triggerMatched` True, agreeing with the `none` run and the trigger SF. Reruns on 1000 events: v2 `none` NANO identical to the pre-change NANO (1925 branches); the 520 histograms identical in contents and variances. v2 `cone` NANO identical to the previous post-change `cone` NANO. v2 `fsr` differs from the previous post-change `fsr` only in `ZmumuLeptons_triggerMatched`, in one event (11479223): the sublead muon (dressed 132.9 GeV, bare 106.4 GeV) goes from False to True. `trig_consistency.py` fsr vs none: 756 comparable rows, 27 of them dressed, 0 differ.

## 2. `selectedLeptonPtrs` now states something false
`python/eventSelection_cff.py:522-527`: the docstring says "pointers ... of dilepton channels (DileptonSelector leptonPtrs)". The error message says "selected-lepton pointers exist for dilepton channels only". After this change, `LeptonMETSelector` puts `leptonPtrs` too. Either reword the docstring and message to the real restriction (event-mode jet collections support dilepton channels only), or lift the guard. Lifting it is a decision for the user, not part of this change.

> Reviewer: resolved. The message ("selectedLeptonPtrs serves dilepton channels only") is now true; the guard is kept. The docstring "(DileptonSelector leptonPtrs)" still describes what the function returns, so it is fine.

## 3. `objectPtrs` index for a leading object that is not element 0 is untested
`plugins/SingleObjectSelector.cc:45` (`objs.ptrAt(lead)`). The `SingleObjectEventSelector` tests (`test/test_modules.cc:226-248`) use the default nMax = 1, so every passing event has exactly one object and `lead` = 0. The mutation `objs.ptrAt(lead)` → `objs.ptrAt(0)` therefore passes all tests: the new checks look only at `size()` and `empty()`. nMax is a free YAML uint (`analysis.schema.yaml:167`). With nMax > 1, `<ch>Objects` would get the extension columns of the wrong object. Add a case with `nMax = cms.uint32(2)`, two objects with the leading one at index 1, and assert `objectPtrs[0].key() == 1`. Then run the mutation above per the cmssw-dev recipe to show the test discriminates.

> Reviewer: resolved. The new test "objectPtrs points to the leading object" (`test_modules.cc:224-236`) uses nMax 2 with the leading object at index 1 and asserts key 1; the mutation `ptrAt(0)` (M8) fails it.

## 4. NANO.md still describes matching to the nearest same-charge object of the (dressed) row
NANO.md is the documentation of the NANO columns (cmssw-dev skill, step 3) and was not changed:
- `simulation/NANO.md:51` (stored objects): "the extension columns those of the nearest same-charge bare object".
- `simulation/NANO.md:164`: "Each row ... is matched to the nearest same-charge PAT object (ΔR < 0.1 ...)".

With dressing, the row is now matched through the lepton it was made from. Before this change line 164 already said ΔR < 0.1, which was wrong under dressing (0.5), so it should now state the source-lepton rule. Line 168 (`triggerMatched`) should follow whatever is decided in item 1.

> Reviewer: open. `simulation/NANO.md:51`, `:164` and `:168` are unchanged. They should say that a dressed row is matched, and `triggerMatched` evaluated, through the lepton it was made from. The implementer hands the wording to the coordinator; this stays open until NANO.md is edited.

## 5. Comment nits
- `plugins/ObjectExtensionTableProducer.cc:28`: the reflowed header comment has a 180-character line; the rest of the file stays at 120 or less.
- `test/test_muonsf.cc:255` says the dressed direction is at "phi 0.058". With the 45 GeV muon of that test, the dressed phi is atan2(40 sin 0.12, 45 + 40 cos 0.12) = 0.0565; 0.058 is the value for the 43 GeV muon of `test_objectext.cc:141`. The `REQUIRE`s below already guarantee the geometry. Delete the number (CLAUDE.md: a wrong comment is repaired by deletion).

> Reviewer: resolved. Line 28 is rewrapped; the only line still at 121 characters (line 26) was there in HEAD too. The phi numbers are gone from both test comments.
