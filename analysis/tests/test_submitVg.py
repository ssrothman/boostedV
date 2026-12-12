"""Known-answer tests of the production merge's provenance check, analysis/studies/vpol/gen/submit_vg.py
provenanceProblems: a complete uniform production passes; a missing chunk, an unsubmitted chunk, a chunk made with
another pass script, a wrong seed, ptmin or nevents, a chunk without a provenance key and submissions with different
inputs are each named; resubmission assigns chunks to their submissions
(python -m unittest tests.test_submitVg from analysis/, dev env)."""
import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studies', 'vpol', 'gen'))
import submit_vg  # noqa: E402

SHA = {'vibegraph': 'a1', 'grid.bin.zst': 'b2', 'reweight_card.dat': 'c3', 'lheChain.py': 'd4', 'lheTruth.py': 'e5'}


def submission(chunk0, jobs, sha=SHA):
    return dict(chunk0=chunk0, jobs=jobs, seed0=500000, nevents=60000, ptmin=180.0, outdir='x', sha256=dict(sha))


def counts(chunk, sha=SHA, seed0=500000):
    prov = {'sha256_' + k: v for k, v in sha.items()}
    prov.update(vibegraph='vibegraph 0.4.0', seed=str(seed0 + chunk), nevents='60000', ptmin='180.0',
                note_sm_weight='anything')
    return {'chunk': chunk, 'provenance': prov}


class Provenance(unittest.TestCase):
    def test_problems(self):
        subs = [submission(0, 3), submission(3, 2)]
        good = [counts(c) for c in range(5)]
        self.assertEqual(submit_vg.provenanceProblems(good, subs), [])
        p = submit_vg.provenanceProblems(good[:2] + good[3:], subs)
        self.assertEqual(p, ['missing chunks: [2]'])
        p = submit_vg.provenanceProblems(good + [counts(5)], subs)
        self.assertEqual(p, ['chunks not in any submission: [5]'])
        edited = copy.deepcopy(good)
        edited[4]['provenance']['sha256_lheChain.py'] = 'zz'
        p = submit_vg.provenanceProblems(edited, subs)
        self.assertEqual(len(p), 1)
        self.assertTrue(p[0].startswith('chunk 4: sha256_lheChain.py zz'))
        p = submit_vg.provenanceProblems(good[:4] + [counts(4, seed0=1)], subs)
        self.assertTrue(p[0].startswith('chunk 4: seed 5'))
        p = submit_vg.provenanceProblems(good, [submission(0, 3), submission(3, 2, dict(SHA, **{'grid.bin.zst': 'q'}))])
        self.assertIn('submissions with different inputs', p)
        for key, value in (('ptmin', '0.0'), ('nevents', '5000'), ('ptmin', None)):
            bad = copy.deepcopy(good)
            if value is None:
                del bad[1]['provenance'][key]
            else:
                bad[1]['provenance'][key] = value
            p = submit_vg.provenanceProblems(bad, subs)
            self.assertEqual(len(p), 1, (key, value))
            self.assertTrue(p[0].startswith('chunk 1: %s %s (submitted ' % (key, value)), p)
        # a chunk run again keeps its submission's provenance
        resub = [dict(submission(0, 3), resubmitted=[[1]]), submission(3, 2)]
        self.assertEqual(submit_vg.provenanceProblems(good, resub), [])

    def test_resubmission(self):
        subs = [submission(0, 3), submission(3, 2), submission(10, 4)]
        self.assertEqual(submit_vg.resubmission(subs, [1, 4, 2, 12]), {0: [1, 2], 1: [4], 2: [12]})
        for c in (5, 14, -1):
            with self.assertRaises(SystemExit):
                submit_vg.resubmission(subs, [c])


if __name__ == '__main__':
    unittest.main()
