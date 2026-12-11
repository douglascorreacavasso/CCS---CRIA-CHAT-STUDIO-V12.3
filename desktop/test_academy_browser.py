import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from academy_browser import launch_options, capture_directory


class PortableBrowser(unittest.TestCase):
    def test_bundled_browser_is_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'bundled'; p.touch()
            for platform in ('win32', 'darwin', 'linux'):
                with self.subTest(platform=platform):
                    options = launch_options(SimpleNamespace(executable_path=str(p)), {}, platform, lambda _: None)
                    self.assertNotIn('executable_path', options)
                    self.assertEqual('args' in options, platform == 'linux')

    def test_explicit_browser(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'browser with spaces'; p.touch()
            result = launch_options(SimpleNamespace(executable_path='absent'), {'CHROMIUM': str(p)}, 'win32')
            self.assertEqual(result['executable_path'], str(p.resolve()))

    def test_invalid_override_is_not_silently_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                launch_options(SimpleNamespace(executable_path='absent'), {'CHROMIUM': str(Path(tmp) / 'missing')}, 'win32')

    def test_system_browser_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'system-chromium'; p.touch()
            result = launch_options(SimpleNamespace(executable_path=str(Path(tmp) / 'missing')), {}, 'linux', lambda name: str(p) if name == 'chromium' else None)
            self.assertEqual(result['executable_path'], str(p.resolve()))

    def test_missing_browser_preserves_playwright_diagnostic(self):
        with tempfile.TemporaryDirectory() as tmp:
            options = launch_options(SimpleNamespace(executable_path=str(Path(tmp) / 'missing')), {}, 'darwin', lambda _: None)
            self.assertEqual(options, {'headless': True})

    def test_captures_isolated_by_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = capture_directory(tmp, {})
            self.assertEqual(p, Path(tmp) / 'captures')
            self.assertTrue(p.is_dir())
            custom = Path(tmp) / 'custom' / 'captures'
            self.assertEqual(capture_directory(tmp, {'CCS_ACADEMY_CAPTURES': str(custom)}), custom.resolve())
            self.assertTrue(custom.is_dir())


if __name__ == '__main__':
    unittest.main()
