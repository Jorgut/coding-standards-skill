import itertools
import unittest
from handoff import CHECKS, ROLES, validate


def packet():
    return {'version': 1, 'task': 'CS-001', 'project': 'coding-standards',
            'base': 'a' * 40, 'candidate': 'b' * 40,
            'artifacts': {key: 'c' * 64 for key in CHECKS},
            'roles': {role: {'status': 'reported', 'candidate': 'b' * 40} for role in ROLES}}


class HandoffTests(unittest.TestCase):
    def test_complete_is_not_authority(self):
        result = validate(packet())
        self.assertTrue(result['metadata_complete'])
        self.assertFalse(result['evidence_verified'])
        self.assertFalse(result['release_authorized'])

    def test_all_receipt_combinations(self):
        for statuses in itertools.product(('pending', 'reported', 'blocked', 'skipped'), repeat=5):
            p = packet()
            for role, status in zip(ROLES, statuses):
                p['roles'][role]['status'] = status
            r = validate(p)
            self.assertEqual(r['metadata_complete'], all(s == 'reported' for s in statuses))
            self.assertFalse(r['release_authorized'])
            self.assertFalse(r['evidence_verified'])

    def test_missing_artifact(self):
        p = packet()
        del p['artifacts']['regression']
        self.assertEqual(validate(p)['missing_artifacts'], ['regression'])
        self.assertFalse(validate(p)['metadata_complete'])

    def test_stale_receipt(self):
        p = packet()
        p['roles']['code-oracle']['candidate'] = p['base']
        with self.assertRaisesRegex(ValueError, 'stale receipt'):
            validate(p)

    def test_no_extra_fields(self):
        p = packet()
        p['approved'] = True
        with self.assertRaises(ValueError):
            validate(p)

    def test_reject_path_or_command(self):
        p = packet()
        p['artifacts']['baseline'] = '../../secret'
        with self.assertRaises(ValueError):
            validate(p)

    def test_invalid_role(self):
        p = packet()
        p['roles']['code-oracle']['status'] = 'verified'
        with self.assertRaises(ValueError):
            validate(p)

    def test_no_missing_role(self):
        p = packet()
        del p['roles']['closeout']
        with self.assertRaises(ValueError):
            validate(p)


if __name__ == '__main__':
    unittest.main()
