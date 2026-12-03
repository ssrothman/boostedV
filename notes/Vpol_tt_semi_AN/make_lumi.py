"""Integrated luminosity of the certified Run 3 data, 2022-2025 (Appendix "Luminosity").

Environment: system python3. Input: lumi_brilcalc.txt in this directory, the output of (BRIL recipe, cms-datasets skill)
    export PATH=$HOME/.local/bin:/cvmfs/cms-bril.cern.ch/brilconda310/bin:$PATH     # brilws 3.9.4
    brilcalc lumi -c web -u /fb --normtag /cvmfs/cms-bril.cern.ch/cms-lumi-pog/Normtags/normtag_PHYSICS.json -i <json>
for the golden JSON files of JSONS, each block headed '== <json>' followed by brilcalc's summary table.
Outputs: numbers_lumi.tex (recorded luminosity per year and total, fb^-1; a year whose summary is missing is '--').
"""
import anNumbers

JSONS = {'TwentyTwo': 'Collisions22/2026-05-28/Cert_Collisions2022_355100_362760_Golden.json',
         'TwentyThree': 'Collisions23/2026-05-28/Cert_Collisions2023_366442_370790_Golden.json',
         'TwentyFour': 'Collisions24/2026-08-04/Cert_Collisions2024_378981_386951_Golden.json',
         'TwentyFive': 'Collisions25/2026-07-30/Cert_Collisions2025_391658_398903_Golden.json'}


def main():
    blocks, cur = {}, None
    for line in open('lumi_brilcalc.txt'):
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
    numbers['lumiTotal'] = '%.0f' % total if complete else '--'
    anNumbers.writeNumbers('numbers_lumi.tex', numbers, __file__)


if __name__ == '__main__':
    main()
