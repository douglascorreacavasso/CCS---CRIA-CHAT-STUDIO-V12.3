"""Verify collected notice bytes in packaged resources and hash actual installers.
No legal authorization or native installation claim follows from these checks.
"""
import argparse
import hashlib
import json
from pathlib import Path

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

def check_notices(source, dist):
    source = source.resolve()
    manifests = ['inventory.json', 'runtime-notices.json']
    for name in manifests:
        data = json.loads((source / name).read_text(encoding='utf-8'))
        assert data['redistribution_authorized'] is False
        for comp in data['components']:
            if not comp['notices']:
                print('REVIEW REQUIRED:', comp['name'], 'no notice located')
            for notice in comp['notices']:
                p = (source / notice['file']).resolve()
                assert p.is_relative_to(source) and p.is_file(), notice
                assert digest(p) == notice['sha256'], notice
    expected = {p.relative_to(source): digest(p) for p in source.rglob('*') if p.is_file()}
    copies = [p.parent for p in dist.rglob('inventory.json') if p.parent.name == 'licencas']
    assert copies, 'No packaged license inventory found in unpacked resources'
    for copy in copies:
        actual = {p.relative_to(copy): digest(p) for p in copy.rglob('*') if p.is_file()}
        assert expected == actual, f'Packaged notice inventory differs: {copy}'
    print(f'APROVADO: {len(expected)} notice files identical across {len(copies)} packaged resource directories; legal review remains pending.')

def hash_artifacts(dist, name):
    suffixes = {'.exe', '.dmg', '.appimage', '.deb'}
    files = sorted(p for p in dist.glob('CriaChat-*') if p.is_file() and p.suffix.lower() in suffixes)
    assert files, 'No installer artifacts found'
    assert Path(name).name == name and name.endswith('.txt')
    (dist / name).write_text(''.join(f'{digest(p)}  {p.name}\n' for p in files), encoding='utf-8')
    print(f'APROVADO: SHA-256 computed for {len(files)} candidate installer files.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path)
    parser.add_argument('--dist', type=Path)
    parser.add_argument('--hash-artifacts', type=Path)
    parser.add_argument('--hash-name', default='SHA256SUMS-candidate.txt')
    args = parser.parse_args()
    if args.hash_artifacts:
        hash_artifacts(args.hash_artifacts, args.hash_name)
    elif args.source and args.dist:
        check_notices(args.source, args.dist)
    else:
        parser.error('provide source and dist, or hash-artifacts')
