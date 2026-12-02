---
name: pog-recommendations
description: Use whenever choosing, implementing, checking or citing a CMS POG recommendation — object IDs, isolation, energy/momentum corrections and smearing, scale factors, JEC/JER, jet ID and veto maps, MET filters, pileup weights, triggers — or picking a correctionlib file version; also for reading the local POG documentation mirrors, refreshing them, and recording questions for a POG.
---

# POG recommendations

## Sources, in order
1. **Local mirrors** (`~/nobackup/cms-wikis/`; CMS-internal: never commit, publish or paste them into anything outside
   this machine, quote only the lines needed):
   | Mirror | Content | Refresh |
   |---|---|---|
   | `muo-wiki/`, `egmdocs/`, `gen_documentation/`, `cms-ppd/`, `cms-analysis-corrections/` | git clones of the GitLab doc repos (`docs/` markdown) | `git -C <mirror> pull` (SSH; allowed without asking) |
   | `jme-docs/` | wget crawl of the six cms-jme*.docs sites: grep `md/<site>/`, HTML in `html/` | needs the user's OTP: its `README.md` |
   `cms-analysis-corrections/` documents which correctionlib file and key to use per era. Pull the relevant git mirror
   before relying on it and report the commit read (`git -C <mirror> log -1 --format='%h %cs'`); for JME, report the
   fetch date and ask the user to refresh when it matters and the crawl is old.
2. **The correction file itself:** `correction summary <file>` (mambaforge `dev` env) shows every correction, its
   inputs, ranges and the source (often a twiki revision).
3. **Twiki pages** (not mirrored) and anything else behind CERN SSO: the user supplies a one-time code, then
   `KRB5CCNAME=FILE:$HOME/.krb5cc_cern /usr/bin/python3 ~/nobackup/cms-wikis/sso_login.py <OTP> <cookies> <URL...>`
   (after `kinit -c FILE:$HOME/.krb5cc_cern <user>@CERN.CH`, which keeps the FNAL ticket); `auth-get-sso-cookie` silently
   saves a non-working cookie when an OTP is required. Cookies last about a day; a page containing `auth.cern.ch/auth/realms`
   means the login lapsed.

## Correction files
- Path: `/cvmfs/cms-griddata.cern.ch/cat/metadata/<POG>/<era-campaign>/<YYYY-MM-DD>/<file>.json.gz`. Always pin a
  dated directory; never `latest/` (it changes under running productions) and never a branch-named directory
  (`newJERFormats`, `add-*`).
- **Version check** whenever a correction is touched (and on request): list the pinned versions in the configs and the
  newest dated directory per POG and era, e.g.
  `grep -rhoE "metadata/[A-Z]+/[^/]+/[^/]+/" simulation/configs/*.yaml | sort -u` then `ls` each base. For a newer
  version, diff the corrections (names and `version` fields; `correction summary` of both) and **report it to the
  user at the top of the reply, every time, and log it in `OPEN_QUESTIONS.md`** (Analysis decisions). Never switch
  versions yourself: a switch changes physics outputs and needs a new production tag.

## Implementing a recommendation
- Cite the exact source (mirror path and commit or fetch date; twiki with `?rev=N`) in the code comment or YAML key
  that implements it, and in the AN (an-writing skill).
- Every deviation from a recommendation is stated in the AN with its reason; meanwhile-choices for unclear points go
  to `OPEN_QUESTIONS.md`.
- Ported tables and binnings (transcription is easy to get wrong; a single constant cited at its use needs none) get
  a test against the source, as
  `EventSelection/test/validation/checkHighPtTables.py` does against the MUO wiki and
  `JetSetup/test/validation/compareCentralJER.py` against the central JER; ported code gets a comparison with the
  POG reference implementation (e.g. `checkMuonCorrections.py` vs `MuonScaRe.py`).
- Configuration wiring and tests of the modules: cmssw-dev skill.

## Questions for a POG
- One item per question in `OPEN_QUESTIONS.md` under the POG's heading: the question, what the code does meanwhile,
  and where the details are. Longer write-ups (evidence, events, files) get their own file, like
  `simulation/pog_question_ak8_corrupt_pt.md`.
- Draft only: contacting a POG (mattermost, e-mail, GitLab issues) is the user's call. When answered, remove the
  item and record the answer in the relevant journal.
