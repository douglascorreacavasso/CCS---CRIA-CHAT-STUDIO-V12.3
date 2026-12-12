"""Portable Chromium selection for the academy smoke test."""
import os
from pathlib import Path
import shutil
import sys


def launch_options(chromium, environ=None, platform=None, which=None):
    environ = os.environ if environ is None else environ
    platform = sys.platform if platform is None else platform
    which = shutil.which if which is None else which
    options = {'headless': True}
    explicit = environ.get('CHROMIUM')
    if explicit:
        path = Path(explicit).expanduser()
        if not path.is_file():
            raise FileNotFoundError('CHROMIUM aponta para um executável inexistente: ' + str(path))
        options['executable_path'] = str(path.resolve())
    elif not Path(chromium.executable_path).is_file():
        for name in ('chromium', 'chromium-browser', 'google-chrome', 'chrome', 'msedge'):
            path = which(name)
            if path and Path(path).is_file():
                options['executable_path'] = str(Path(path).resolve())
                break
    if platform.startswith('linux'):
        options['args'] = ['--disable-dev-shm-usage']
    return options


def capture_directory(temporary_root, environ=None):
    environ = os.environ if environ is None else environ
    configured = environ.get('CCS_ACADEMY_CAPTURES')
    path = Path(configured).expanduser().resolve() if configured else Path(temporary_root) / 'captures'
    path.mkdir(parents=True, exist_ok=True)
    return path
