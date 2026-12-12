"""Inventory the installed Python runtime dependency closure and original notices.

Not an authorization, legal opinion or complete SBOM. No network or customer data.
Run in the actual target build environment; artifacts must be reviewed per platform.
"""
import argparse
import hashlib
import importlib.metadata as md
import json
import shutil
import subprocess
import sys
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

def runtime_notices(output):
    """Collect notices from the installed build toolchains, not assumed licenses."""
    node = shutil.which('node')
    node_root = Path(node).resolve().parent if node else None
    python_root = Path(sys.base_prefix)
    electron = ROOT/'node_modules'/'electron'/'dist'
    specs = [
        ('Python', sys.version.split()[0], [
            python_root/'LICENSE.txt', python_root/'LICENSE',
            python_root/'Lib'/'LICENSE.txt',
            python_root/'lib'/f'python{sys.version_info.major}.{sys.version_info.minor}'/'LICENSE.txt']),
        ('Node.js', subprocess.check_output([node,'--version'], text=True).strip() if node else None,
            [p/n for p in (node_root,node_root.parent) for n in ('LICENSE','LICENSE.txt')] if node_root else []),
        ('Electron/Chromium', json.loads((ROOT/'node_modules/electron/package.json').read_text(encoding='utf-8')).get('version')
            if (ROOT/'node_modules/electron/package.json').is_file() else None,
            [electron/'LICENSE',electron/'LICENSE.electron.txt',electron/'LICENSES.chromium.html',
             electron/'Electron.app/Contents/Resources/LICENSE',
             electron/'Electron.app/Contents/Resources/LICENSES.chromium.html']),
    ]
    records=[]
    for name,version,candidates in specs:
        key=name.lower().replace('/','-').replace('.','-')
        item={'name':name,'version':version,'notices':[],'review':'PENDING'}
        seen=set()
        for source in candidates:
            if not source.is_file():
                continue
            content=source.read_bytes()
            digest=hashlib.sha256(content).hexdigest()
            if digest in seen:
                continue
            seen.add(digest)
            target=output/'notices'/key/(digest[:12]+'-'+source.name)
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(content)
            item['notices'].append({'file':target.relative_to(output).as_posix(),'sha256':digest})
        item['status']='FOUND_NOTICES_NOT_REVIEWED' if seen else 'NOT_FOUND_REQUIRES_REVIEW'
        records.append(item)
    data={'scope':'notices available in installed build toolchains; not a complete license assessment',
          'redistribution_authorized':False,'components':records}
    (output/'runtime-notices.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for item in records:
        print(item['name'],item['version'],item['status'],len(item['notices']))
    return data

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--runtime-notices', action='store_true')
    args = parser.parse_args()
    result = inventory(ROOT/'requirements-runtime.txt', args.output)
    if args.runtime_notices:
        runtime_notices(args.output)
    print(f"Inventário: {len(result['components'])} dependências Python instaladas; revisão legal pendente.")
