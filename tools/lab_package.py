#!/usr/bin/env python3
"""Lab builds for publish-lab.yml. Never used by the release path.

inject: add a patch from tools/research/lab-tests/ to the end of the variant's
        series in the runner's working copy of config/patches.json.
relabel: turn the built ZIP into turnip_amaral_..._lab-<name>.zip, with the same
        ELF and meta.json marked lab-<name>, byte-for-byte deterministic, and
        write LAB_MANIFEST_<variant>.json.
"""
import argparse
import hashlib
import json
import pathlib
import re
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
LABS = ROOT / 'tools/research/lab-tests'
NAME = re.compile(r'[a-z0-9][a-z0-9-]{0,31}')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def lab_patch(path):
    patch = (ROOT / path).resolve()
    if LABS.resolve() not in patch.parents or patch.suffix != '.patch' or not patch.is_file():
        raise SystemExit('lab patch must be a .patch under tools/research/lab-tests/')
    return patch


def inject(args):
    lab_patch(args.patch)
    manifest_path = ROOT / 'config/patches.json'
    manifest = json.loads(manifest_path.read_text())
    key = 'oneui_extra' if args.variant == 'oneui' else 'standard'
    if args.patch in manifest['standard'] + manifest['oneui_extra']:
        raise SystemExit('lab patch already in the series')
    manifest[key].append(args.patch)
    manifest_path.write_text(json.dumps(manifest, indent=2) + '\n')
    print(f'{args.variant}: lab patch {args.patch} appended to {key}')


def relabel(args):
    if not NAME.fullmatch(args.name):
        raise SystemExit('invalid lab name')
    patch = lab_patch(args.patch)
    dist = pathlib.Path(args.dist)
    zips = [p for p in dist.glob('turnip_amaral_*.zip') if '_lab-' not in p.name]
    if len(zips) != 1:
        raise SystemExit(f'expected one built ZIP in {dist}, found {len(zips)}')
    src = zips[0]
    record = dict(line.split('=', 1) for line in
                  (dist / f'REPRODUCIBILITY_{args.variant}.txt').read_text().splitlines())
    if record.get('reproducible') != 'true' or record.get('artifact') != src.name \
            or record.get('artifact_sha256') != sha(src.read_bytes()):
        raise SystemExit('built ZIP does not match its reproducibility record')
    out = dist / (src.stem + f'_lab-{args.name}.zip')
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(out, 'w') as zout:
        for info in zin.infolist():
            data = zin.read(info)
            if info.filename == 'meta.json':
                meta = json.loads(data)
                meta['name'] = f"{meta['name']} lab-{args.name}"
                meta['description'] = f"{meta['name']} · {meta['driverVersion']}"
                meta['packageVersion'] = f"{meta['packageVersion']}-lab-{args.name}"
                data = (json.dumps(meta, indent=2, ensure_ascii=False) + '\n').encode()
            elif info.filename == 'libvulkan_freedreno.so':
                elf = sha(data)
                if elf != record.get('elf_sha256'):
                    raise SystemExit('ELF does not match its reproducibility record')
            new = zipfile.ZipInfo(info.filename, date_time=info.date_time)
            new.external_attr = info.external_attr
            new.create_system = info.create_system
            zout.writestr(new, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    src.unlink()
    lab = {
        'schema': 1, 'variant': args.variant, 'lab_name': args.name,
        'lab_patch': args.patch, 'lab_patch_sha256': sha(patch.read_bytes()),
        'source_commit': args.source, 'built_artifact': src.name,
        'built_artifact_sha256': record['artifact_sha256'],
        'artifact': out.name, 'artifact_sha256': sha(out.read_bytes()), 'elf_sha256': elf,
        'package_version': meta['packageVersion'], 'independent_builds': 2, 'reproducible': True,
        'hardware': 'not-run', 'cts': 'not-run', 'vvl': 'not-run',
    }
    (dist / f'LAB_MANIFEST_{args.variant}.json').write_text(json.dumps(lab, indent=2) + '\n')
    print(json.dumps(lab, indent=2))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest='cmd', required=True)
    i = sub.add_parser('inject')
    i.add_argument('--variant', choices=('standard', 'oneui'), required=True)
    i.add_argument('--patch', required=True)
    r = sub.add_parser('relabel')
    r.add_argument('--variant', choices=('standard', 'oneui'), required=True)
    r.add_argument('--patch', required=True)
    r.add_argument('--name', required=True)
    r.add_argument('--source', required=True)
    r.add_argument('--dist', required=True)
    a = p.parse_args()
    inject(a) if a.cmd == 'inject' else relabel(a)
