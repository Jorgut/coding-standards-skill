import copy
import json
import random
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import component_libraries as cl


def manifest(name):
    return {'artifact_type': 'component-library', 'name': name, 'version': '1', 'ecosystem': 'react', 'capabilities': ['frontend-ui']}


def write_manifest(root, name):
    root.mkdir(parents=True, exist_ok=True)
    (root / cl.MANIFEST_NAME).write_text(json.dumps(manifest(name)), encoding='utf-8')


class PilotTests(unittest.TestCase):
    def test_matching_contract_seeded(self):
        rng = random.Random(624)
        alphabet = ['a', 'b', 'c', 'd']
        for _ in range(512):
            libraries = [{'name': str(i), 'capabilities': rng.choices(alphabet, k=rng.randrange(1, 9))} for i in range(rng.randrange(0, 17))]
            requested = rng.choices(alphabet, k=rng.randrange(0, 9))
            before = copy.deepcopy(libraries)
            before_requested = requested[:]
            expected = []
            for library in before:
                matched = [c for c in library['capabilities'] if any(c == r for r in requested)]
                if matched:
                    expected.append({**library, 'matched_capabilities': matched})
            self.assertEqual(cl.match(libraries, requested), expected)
            self.assertEqual(cl.match(libraries, requested + requested), expected)
            self.assertEqual(libraries, before)
            self.assertEqual(requested, before_requested)

    def test_discovery_read_only_duplicate_roots_and_exclusions(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            write_manifest(root / 'one', 'B')
            write_manifest(root / 'two', 'A')
            for name in cl.EXCLUDE_DIRS:
                write_manifest(root / name, 'excluded')
            before = {str(p.relative_to(root)): p.read_bytes() for p in root.rglob('*') if p.is_file()}
            result = cl.discover([root, root / 'one', root / 'two' / cl.MANIFEST_NAME, root])
            self.assertEqual([r['name'] for r in result], ['A', 'B'])
            self.assertEqual({str(p.relative_to(root)): p.read_bytes() for p in root.rglob('*') if p.is_file()}, before)

    def test_symlink_boundary_observation(self):
        # Characterization test, not an assertion of an agreed security policy.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / 'scope'
            outside = Path(d) / 'outside'
            root.mkdir()
            write_manifest(outside, 'external')
            (root / cl.MANIFEST_NAME).symlink_to(outside / cl.MANIFEST_NAME)
            discovered = cl.discover([root])
            self.assertEqual([r['name'] for r in discovered], ['external'])
            self.assertFalse((root / cl.MANIFEST_NAME).resolve().is_relative_to(root))


if __name__ == '__main__':
    unittest.main()
