# Backup Snapshot

Create a ZIP backup and SHA-256 manifest, without overwriting existing archives. Requires Python 3.9+.

```sh
python backup.py /path/to/folder /path/outside/folder/backup.zip
```

Symbolic links are skipped. Output must be outside the source folder. ZIP archives are not encrypted; protect sensitive backups separately.
