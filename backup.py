#!/usr/bin/env python3
"""Create a ZIP snapshot with a SHA-256 manifest."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED


def backup(source, output):
    source = source.resolve()
    output = output.resolve()
    if source == output or source in output.parents:
        raise ValueError('Output must be outside the source directory')
    if output.exists():
        raise FileExistsError(f'Output already exists: {output}')
    manifest = {'created_utc': datetime.now(timezone.utc).isoformat(), 'files': {}}
    created = False
    try:
        with ZipFile(output, 'x', compression=ZIP_DEFLATED) as archive:
            created = True
            for path in sorted(source.rglob('*')):
                if path.is_symlink() or not path.is_file():
                    continue
                relative = path.relative_to(source).as_posix()
                if relative == '_backup_manifest.json':
                    raise ValueError('Source contains reserved _backup_manifest.json filename')
                hasher = hashlib.sha256()
                with path.open('rb') as inp, archive.open(relative, 'w') as out:
                    while chunk := inp.read(1024 * 1024):
                        hasher.update(chunk)
                        out.write(chunk)
                manifest['files'][relative] = hasher.hexdigest()
            archive.writestr('_backup_manifest.json', json.dumps(manifest, indent=2))
    except Exception:
        if created:
            output.unlink(missing_ok=True)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if not args.source.is_dir():
        parser.error('source must be a directory')
    try:
        backup(args.source, args.output)
    except (ValueError, OSError) as exc:
        parser.exit(1, f'Error: {exc}\n')
    print(f'Backup saved: {args.output}')


if __name__ == '__main__':
    main()
