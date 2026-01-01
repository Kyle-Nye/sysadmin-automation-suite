#!/usr/bin/env python3
"""
Backup Rotator Utility
======================
Automates directory compression and implements retention policies.
Demonstrates file automation and archiving best practices.

Author: Kyle Nye
Purpose: Portfolio demonstration of backup automation capabilities
"""

import argparse
import shutil
import os
import sys
from pathlib import Path
from datetime import datetime, timedelta
import tarfile


class BackupRotator:
    """Handles automated backup creation and rotation with retention policies."""

    def __init__(self, source_dir, backup_dir=None, retention_days=7, dry_run=False):
        """
        Initialize the backup rotator.

        Args:
            source_dir: Directory to backup
            backup_dir: Where to store backups (default: source_dir/backups)
            retention_days: Days to keep old backups (default: 7)
            dry_run: Show actions without executing (default: False)
        """
        self.source_dir = Path(source_dir).resolve()
        self.retention_days = retention_days
        self.dry_run = dry_run

        # Default backup directory is a 'backups' folder in source
        if backup_dir:
            self.backup_dir = Path(backup_dir).resolve()
        else:
            self.backup_dir = self.source_dir.parent / f"{self.source_dir.name}_backups"

        self.timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.backup_name = f"{self.source_dir.name}_backup_{self.timestamp}.tar.gz"

    def validate_paths(self):
        """Validate source directory exists and is accessible."""
        if not self.source_dir.exists():
            raise FileNotFoundError(f"Source directory not found: {self.source_dir}")

        if not self.source_dir.is_dir():
            raise ValueError(f"Source path is not a directory: {self.source_dir}")

        # Check read permissions
        if not os.access(self.source_dir, os.R_OK):
            raise PermissionError(f"No read permission for: {self.source_dir}")

        # Create backup directory if it doesn't exist
        if not self.backup_dir.exists():
            if self.dry_run:
                print(f"[DRY RUN] Would create backup directory: {self.backup_dir}")
            else:
                self.backup_dir.mkdir(parents=True, exist_ok=True)
                print(f"Created backup directory: {self.backup_dir}")

    def calculate_directory_size(self, path):
        """Calculate total size of directory in bytes."""
        total_size = 0
        try:
            for entry in os.scandir(path):
                if entry.is_file(follow_symlinks=False):
                    total_size += entry.stat().st_size
                elif entry.is_dir(follow_symlinks=False):
                    total_size += self.calculate_directory_size(entry.path)
        except PermissionError:
            # Skip directories we can't read
            pass
        return total_size

    def format_size(self, size_bytes):
        """Convert bytes to human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} PB"

    def create_backup(self):
        """Create a compressed tar.gz archive of the source directory."""
        backup_path = self.backup_dir / self.backup_name

        if self.dry_run:
            print(f"\n[DRY RUN] Would create backup:")
            print(f"  Source: {self.source_dir}")
            print(f"  Destination: {backup_path}")
            # Estimate size
            source_size = self.calculate_directory_size(self.source_dir)
            print(f"  Estimated source size: {self.format_size(source_size)}")
            return None

        print(f"\nCreating backup archive...")
        print(f"  Source: {self.source_dir}")
        print(f"  Destination: {backup_path}")

        try:
            # Create tar.gz archive
            # Using the 'w:gz' mode creates a gzip-compressed tar archive
            with tarfile.open(backup_path, "w:gz") as tar:
                # Add the directory to the archive
                # arcname ensures the archive doesn't include the full path
                tar.add(
                    self.source_dir,
                    arcname=self.source_dir.name,
                    recursive=True
                )

            # Get file sizes
            backup_size = backup_path.stat().st_size
            source_size = self.calculate_directory_size(self.source_dir)
            compression_ratio = (1 - backup_size / source_size) * 100 if source_size > 0 else 0

            print(f"\n✓ Backup created successfully!")
            print(f"  Original size: {self.format_size(source_size)}")
            print(f"  Backup size: {self.format_size(backup_size)}")
            print(f"  Compression ratio: {compression_ratio:.1f}%")
            print(f"  Location: {backup_path}")

            return backup_path

        except Exception as e:
            raise IOError(f"Failed to create backup: {e}")

    def rotate_old_backups(self):
        """Delete backup archives older than retention period."""
        if not self.backup_dir.exists():
            print("\nNo backup directory found. Skipping rotation.")
            return

        cutoff_date = datetime.now() - timedelta(days=self.retention_days)
        deleted_count = 0
        deleted_size = 0
        kept_count = 0

        print(f"\nRotating backups (retention: {self.retention_days} days)...")
        print(f"Cutoff date: {cutoff_date.strftime('%Y-%m-%d %H:%M:%S')}")
        print("-" * 70)

        # Find all .tar.gz files in backup directory
        backup_files = sorted(self.backup_dir.glob("*.tar.gz"))

        if not backup_files:
            print("No existing backups found.")
            return

        for backup_file in backup_files:
            try:
                # Get file modification time
                file_mtime = datetime.fromtimestamp(backup_file.stat().st_mtime)
                file_size = backup_file.stat().st_size
                age_days = (datetime.now() - file_mtime).days

                if file_mtime < cutoff_date:
                    # File is older than retention period
                    if self.dry_run:
                        print(f"[DRY RUN] Would delete: {backup_file.name}")
                        print(f"  Age: {age_days} days | Size: {self.format_size(file_size)}")
                    else:
                        print(f"Deleting: {backup_file.name}")
                        print(f"  Age: {age_days} days | Size: {self.format_size(file_size)}")
                        backup_file.unlink()
                        deleted_count += 1
                        deleted_size += file_size
                else:
                    print(f"Keeping: {backup_file.name}")
                    print(f"  Age: {age_days} days | Size: {self.format_size(file_size)}")
                    kept_count += 1

            except Exception as e:
                print(f"Warning: Could not process {backup_file.name}: {e}", file=sys.stderr)

        print("-" * 70)
        if self.dry_run:
            print(f"\n[DRY RUN] Summary:")
            print(f"  Would delete: {deleted_count} file(s)")
            print(f"  Would keep: {kept_count} file(s)")
        else:
            print(f"\nRotation Summary:")
            print(f"  Deleted: {deleted_count} file(s) ({self.format_size(deleted_size)})")
            print(f"  Kept: {kept_count} file(s)")

    def run(self):
        """Execute the full backup and rotation process."""
        print("="*70)
        print("BACKUP ROTATOR")
        print("="*70)

        if self.dry_run:
            print("\n*** DRY RUN MODE - No changes will be made ***\n")

        # Validate paths
        self.validate_paths()

        # Create new backup
        self.create_backup()

        # Rotate old backups
        self.rotate_old_backups()

        print("\n" + "="*70)
        print("Backup process completed successfully!")
        print("="*70 + "\n")


def main():
    """Main entry point for the backup rotator."""
    parser = argparse.ArgumentParser(
        description='Automated backup creation and rotation utility.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Create backup with default 7-day retention
  python backup_rotator.py --source /var/www/myapp

  # Custom retention period
  python backup_rotator.py --source /etc/nginx --retention 14

  # Specify custom backup location
  python backup_rotator.py --source /data --backup-dir /mnt/backups

  # Dry run to preview actions
  python backup_rotator.py --source /data --dry-run

  # Rotate only (skip new backup creation)
  python backup_rotator.py --source /data --rotate-only
        """
    )

    parser.add_argument(
        '-s', '--source',
        required=True,
        help='Source directory to backup'
    )

    parser.add_argument(
        '-b', '--backup-dir',
        help='Directory to store backups (default: <source>_backups)'
    )

    parser.add_argument(
        '-r', '--retention',
        type=int,
        default=7,
        help='Days to retain old backups (default: 7)'
    )

    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be done without making changes'
    )

    parser.add_argument(
        '--rotate-only',
        action='store_true',
        help='Only rotate old backups, do not create new backup'
    )

    args = parser.parse_args()

    # Validate retention days
    if args.retention < 1:
        print("ERROR: Retention days must be at least 1", file=sys.stderr)
        return 1

    try:
        rotator = BackupRotator(
            source_dir=args.source,
            backup_dir=args.backup_dir,
            retention_days=args.retention,
            dry_run=args.dry_run
        )

        if args.rotate_only:
            # Only validate and rotate
            rotator.validate_paths()
            rotator.rotate_old_backups()
        else:
            # Full backup and rotation
            rotator.run()

        return 0

    except FileNotFoundError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    except PermissionError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"UNEXPECTED ERROR: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 2


if __name__ == "__main__":
    sys.exit(main())
