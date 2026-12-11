import copy
import random
import unittest
from invariants import check


def model():
    return {'states': {'a': {'balance': 1}, 'b': {'balance': 0}, 'c': {'balance': -1}},
            'initial': ['a'], 'edges': [{'from': 'a', 'to': 'b', 'action': 'withdraw'},
                                      {'from': 'b', 'to': 'a', 'action': 'deposit'}],
            'invariants': [{'id': 'nonnegative', 'field': 'balance', 'op': 'ge', 'value': 0}]}


class Tests(unittest.TestCase):
    def test_complete_cycle_unreachable_bad_state(self):
        r = check(model())
        self.assertTrue(r['complete'])
        self.assertEqual(r['visited'], 2)
        self.assertEqual(r['results'][0]['status'], 'finite-model-checked')

    def test_shortest_counterexample(self):
        m = model()
        m['edges'] += [{'from': 'b', 'to': 'c', 'action': 'overdraw'},
                       {'from': 'a', 'to': 'c', 'action': 'direct'}]
        r = check(m)['results'][0]
        self.assertEqual(r['status'], 'falsified')
        self.assertEqual(r['counterexample']['steps'], [m['edges'][-1]])

    def test_initial_failure(self):
        m = model()
        m['initial'] = ['a', 'c']
        self.assertEqual(check(m)['results'][0]['counterexample']['steps'], [])

    def test_budget_unknown(self):
        r = check(model(), 1)
        self.assertFalse(r['complete'])
        self.assertEqual(r['results'][0]['status'], 'unknown')

    def test_partial_preserves_falsification(self):
        m = model()
        m['initial'] = ['c', 'a']
        r = check(m, 1)
        self.assertFalse(r['complete'])
        self.assertEqual(r['results'][0]['status'], 'falsified')

    def test_invalid_field_type(self):
        m = model()
        m['states']['c']['balance'] = False
        with self.assertRaises(ValueError):
            check(m)

    def test_invalid_transition_and_duplicate_rule(self):
        m = model()
        m['edges'][0]['to'] = 'missing'
        with self.assertRaises(ValueError):
            check(m)
        m = model()
        m['invariants'] *= 2
        with self.assertRaises(ValueError):
            check(m)

    def test_seeded_graphs_against_fixed_point(self):
        rng = random.Random(624)
        for _ in range(200):
            n = rng.randrange(1, 12)
            names = [str(i) for i in range(n)]
            m = {'states': {s: {'balance': rng.randrange(-1, 3)} for s in names},
                 'initial': ['0'], 'edges': [], 'invariants': model()['invariants']}
            for a in names:
                for b in names:
                    if rng.random() < .2:
                        m['edges'].append({'from': a, 'to': b, 'action': 'move'})
            reachable = {'0'}
            while True:
                nxt = reachable | {e['to'] for e in m['edges'] if e['from'] in reachable}
                if nxt == reachable:
                    break
                reachable = nxt
            before = copy.deepcopy(m)
            r = check(m)
            self.assertEqual(m, before)
            self.assertEqual(r['visited'], len(reachable))
            bad = any(m['states'][s]['balance'] < 0 for s in reachable)
            self.assertEqual(r['results'][0]['status'], 'falsified' if bad else 'finite-model-checked')


if __name__ == '__main__':
    unittest.main()
