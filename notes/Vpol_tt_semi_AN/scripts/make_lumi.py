"""Integrated luminosity of the certified Run 3 data, 2022-2026 (Appendix "Luminosity").

Environment: system python3. Input: lumi_brilcalc.txt in the AN's data/ (anPaths.DATA), the output of (BRIL recipe, cms-datasets skill)
    export PATH=$HOME/.local/bin:/cvmfs/cms-bril.cern.ch/brilconda310/bin:$PATH     # brilws 3.9.4
    brilcalc lumi -c web -u /fb --normtag /cvmfs/cms-bril.cern.ch/cms-lumi-pog/Normtags/normtag_PHYSICS.json -i <json>
for the golden JSON files of JSONS, each block headed '== <json>' followed by brilcalc's summary table; 2025 and 2026
without --normtag (online luminosity), as the PPD recommendations (2025: 20 Jan 2026; 2026: 19 Jun 2026) do while
normtag_PHYSICS has no runs of those years.
Outputs: numbers_lumi.tex (recorded luminosity per year, fb^-1, '--' for a year whose summary is missing; the total over
the years with a summary, lumiYears naming them, and lumiScale = sqrt(total / 100 fb^-1)).
"""
import os

import anNumbers
import anPaths

JSONS = {'TwentyTwo': 'Collisions22/2026-05-28/Cert_Collisions2022_355100_362760_Golden.json',
         'TwentyThree': 'Collisions23/2026-05-28/Cert_Collisions2023_366442_370790_Golden.json',
         'TwentyFour': 'Collisions24/2026-08-04/Cert_Collisions2024_378981_386951_Golden.json',
         'TwentyFive': 'Collisions25/2026-07-30/Cert_Collisions2025_391658_398903_Golden.json',
         'TwentySix': 'Collisions26/2026-08-31/Cert_Collisions2026_401624_403937_golden.json'}


def main():
    blocks, cur = {}, None
    for line in open(os.path.join(anPaths.DATA, 'lumi_brilcalc.txt')):
        if line.startswith('== '):
            cur = line[3:].strip()
            blocks[cur] = []
        elif cur is not None:
            blocks[cur].append(line)
    numbers, total, complete = {}, 0.0, True
    for key, js in JSONS.items():
        rows = [l.split('|') for l in blocks.get(js, []) if l.startswith('|') and l.split('|')[1].strip().isdigit()]
        if rows:
            rec = float(rows[0][6])
            numbers['lumi' + key] = '%.1f' % rec
            total += rec
        else:
            numbers['lumi' + key] = '--'
            complete = False
        numbers['lumiJson' + key] = js.split('/')[-1].replace('_', '\\_')
    # the total is over the years with a summary; the AN names them (lumiYears)
    have = [k for k in JSONS if numbers['lumi' + k] != '--']
    years = {'TwentyTwo': 2022, 'TwentyThree': 2023, 'TwentyFour': 2024, 'TwentyFive': 2025, 'TwentySix': 2026}
    numbers['lumiTotal'] = '%.0f' % total
    numbers['lumiYears'] = '%d--%d' % (years[have[0]], years[have[-1]]) if len(have) > 1 else '%d' % years[have[0]]
    numbers['lumiScale'] = '%.1f' % (total / 100) ** 0.5
    numbers['lumiComplete'] = 'yes' if complete else 'no'
    anNumbers.writeNumbers('numbers_lumi.tex', numbers, __file__)


if __name__ == '__main__':
    main()
