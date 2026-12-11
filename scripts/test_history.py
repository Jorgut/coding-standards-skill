import random
import subprocess
import tempfile
import unittest
from history import scan, validate


class HistoryTests(unittest.TestCase):
    def test_scan_seeded_history(self):
        with tempfile.TemporaryDirectory() as d:
            def git(*args):
                return subprocess.check_output(['git', '-C', d, *args]).decode().strip()
            git('init', '-q')
            git('config', 'user.email', 'test@example.invalid')
            git('config', 'user.name', 'Test')
            rng = random.Random(624)
            expected = []
            for i in range(24):
                fix = rng.choice([True, False])
                git('commit', '--allow-empty', '-qm', ('fix: ' if fix else 'docs: ') + str(i))
                expected.insert(0, (git('rev-parse', 'HEAD'), fix))
            for limit in range(1, 26):
                r = scan(d, 'HEAD', limit)
                self.assertEqual(r['scanned'], min(limit, 24))
                self.assertEqual(r['truncated'], limit < 24)
                self.assertEqual([x['source_sha'] for x in r['candidates']],
                                 [sha for sha, fix in expected[:limit] if fix])
                self.assertTrue(all('subject' not in x for x in r['candidates']))
            self.assertEqual(git('status', '--porcelain'), '')

    def test_missing_candidate(self):
        r = {'candidates': [{'source_sha': 'a' * 40}]}
        self.assertEqual(validate(r, [])['missing_candidates'], ['a' * 40])

    def test_reject_empty_verified(self):
        with self.assertRaisesRegex(ValueError, 'missing evidence'):
            validate({'candidates': []}, [{'source_sha': 'a' * 40, 'status': 'verified-property'}])

    def test_reject_duplicate(self):
        row = {'source_sha': 'a' * 40, 'status': 'pending'}
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            validate({'candidates': []}, [row, row])

    def test_reject_null_reason(self):
        with self.assertRaisesRegex(ValueError, 'missing disposition'):
            validate({'candidates': []}, [{'source_sha': 'a' * 40, 'status': 'duplicate', 'reason': None}])

    def test_verified_schema_is_not_proof(self):
        row = dict.fromkeys(['contract', 'test_id', 'replay_command', 'evidence',
                            'negative_control', 'positive_control', 'property'], 'example')
        row.update(source_sha='a' * 40, status='verified-property')
        result = validate({'candidates': [{'source_sha': 'a' * 40}]}, [row])
        self.assertEqual(result['mapped_candidates'], 1)
        self.assertFalse(result['evidence_verified'])


if __name__ == '__main__':
    unittest.main()
