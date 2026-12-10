import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from measure import benchmark, reduction


class MeasureTests(unittest.TestCase):
    def test_benchmark_equivalent_output(self):
        cmd = [sys.executable, '-c', 'print(42)']
        result = benchmark(cmd, cmd, '.', '.', runs=3, warmup=0)
        self.assertEqual(len(result['samples_ms']['baseline']), 3)
        self.assertGreater(result['speedup'], 0)

    def test_benchmark_rejects_mismatch(self):
        with self.assertRaisesRegex(ValueError, 'stdout mismatch'):
            benchmark([sys.executable, '-c', 'print(1)'], [sys.executable, '-c', 'print(2)'], '.', '.', 3, 0)

    def test_benchmark_rejects_failure(self):
        with self.assertRaises(subprocess.CalledProcessError):
            benchmark([sys.executable, '-c', 'raise SystemExit(1)'], [sys.executable, '-c', 'print(1)'], '.', '.', 3, 0)

    def test_reduction_scoped_commits(self):
        with tempfile.TemporaryDirectory() as d:
            def git(*args):
                return subprocess.check_output(['git', '-C', d, *args], stderr=subprocess.DEVNULL).decode().strip()
            git('init', '-q')
            git('config', 'user.email', 'test@example.invalid')
            git('config', 'user.name', 'Test')
            p = Path(d)
            (p / 'src').mkdir()
            (p / 'tests').mkdir()
            (p / 'src/a.js').write_text('a\nb\nc\nd\n')
            (p / 'tests/a.js').write_text('test\n')
            git('add', '.')
            git('commit', '-qm', 'base')
            base = git('rev-parse', 'HEAD')
            (p / 'src/a.js').write_text('a\nb\n')
            git('commit', '-qam', 'candidate')
            result = reduction(d, base, 'HEAD', ['.js'], [], ['tests'])
            self.assertEqual(result['baseline']['physical_lines'], 4)
            self.assertEqual(result['candidate']['physical_lines'], 2)
            self.assertEqual(result['baseline']['file_counts']['excluded'], 1)
            self.assertEqual(result['reduction_percent'], 50)
            self.assertEqual(git('status', '--porcelain'), '')


if __name__ == '__main__':
    unittest.main()
