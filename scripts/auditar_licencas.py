"""Inventory the installed Python runtime dependency closure and original notices.

Not an authorization, legal opinion or complete SBOM. No network or customer data.
Run in the actual target build environment; artifacts must be reviewed per platform.
"""
import argparse
import hashlib
import importlib.metadata as md
import json
from pathlib import Path
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

ROOT = Path(__file__).resolve().parents[1]

def inventory(requirements, output):
    pending = [Requirement(line.strip()) for line in requirements.read_text(encoding='utf-8').splitlines()
               if line.strip() and not line.lstrip().startswith('#')]
    found = {}
    notices = output / 'notices'
    notices.mkdir(parents=True, exist_ok=True)
    while pending:
        req = pending.pop()
        if req.marker and not req.marker.evaluate({'extra': ''}):
            continue
        key = canonicalize_name(req.name)
        dist = md.distribution(req.name)
        if not req.specifier.contains(dist.version, prereleases=True):
            raise ValueError(f'{req.name}: {dist.version} does not satisfy {req.specifier}')
        if key in found:
            continue
        meta = dist.metadata
        entry = {'name': meta.get('Name', req.name), 'version': dist.version,
                 'license_expression': meta.get('License-Expression'),
                 'license_metadata': meta.get('License'),
                 'license_classifiers': [v for v in meta.get_all('Classifier', []) if v.startswith('License ::')],
                 'notices': [], 'review': 'PENDING'}
        found[key] = entry
        for f in dist.files or []:
            name = Path(str(f)).name.lower()
            if not name.startswith(('license', 'licence', 'copying', 'notice', 'copyright', 'authors', 'credits')):
                continue
            if '..' in f.parts or Path(str(f)).is_absolute():
                continue
            original = Path(dist.locate_file(f))
            if not original.is_file():
                continue
            content = original.read_bytes()
            digest = hashlib.sha256(content).hexdigest()
            target = notices / key / (digest[:12]+'-'+Path(str(f)).name)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
            entry['notices'].append({'original': str(f), 'file': target.relative_to(output).as_posix(), 'sha256': digest})
        pending.extend(Requirement(r) for r in dist.requires or [])
    report = {'scope': 'installed Python runtime dependency closure; optional extras excluded',
              'review_status': 'PENDING', 'redistribution_authorized': False,
              'outside_scope': ['Python interpreter', 'Node.js', 'Electron/Chromium', 'Go/PyInstaller bootloaders', 'assets', 'external platforms'],
              'components': [found[k] for k in sorted(found)]}
    (output/'inventory.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    return report

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = inventory(ROOT/'requirements-runtime.txt', args.output)
    print(f"Inventário: {len(result['components'])} dependências Python instaladas; revisão legal pendente.")
