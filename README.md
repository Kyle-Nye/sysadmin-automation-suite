# SysAdmin Automation Suite

**Standard Operating Procedure (SOP) - v1.0**

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Prerequisites](#prerequisites)
3. [Installation](#installation)
4. [Usage Guide](#usage-guide)
   - [Log Analyzer](#1-log-analyzer)
   - [Backup Rotator](#2-backup-rotator)
   - [Server Health Check](#3-server-health-check)
5. [Troubleshooting](#troubleshooting)
6. [Best Practices](#best-practices)
7. [Contributing](#contributing)
8. [License](#license)

---

## Project Overview

The **SysAdmin Automation Suite** is a collection of production-ready scripts designed to automate common system administration tasks. This toolkit demonstrates core IT operations competencies including:

- **Log Analysis**: Parse and analyze system logs using regex pattern matching
- **Backup Automation**: Automated file archiving with retention policies
- **System Monitoring**: Health checks for disk, memory, and critical services
- **Infrastructure as Code**: Well-documented, reusable automation scripts

### Use Cases

- Daily server health monitoring
- Automated log analysis and incident detection
- Scheduled backup operations with automatic cleanup
- Security audit log review
- System performance diagnostics

### Repository Structure

```
sysadmin-automation-suite/
├── README.md                     # This SOP document
├── requirements.txt              # Python dependencies
├── .gitignore                   # Version control exclusions
├── scripts/
│   ├── python/
│   │   ├── log_analyzer.py      # Log parsing and analysis utility
│   │   └── backup_rotator.py    # Backup creation and rotation tool
│   └── bash/
│       └── server_health.sh     # System health diagnostics script
└── data/
    └── sample.log               # Sample log file for testing
```

---

## Prerequisites

### System Requirements

- **Operating System**: Linux (Ubuntu 18.04+, CentOS 7+, RHEL 7+) or macOS
- **Python**: Version 3.6 or higher
- **Bash**: Version 4.0 or higher
- **Disk Space**: Minimum 100MB free space for operations

### Required Permissions

- **Read Access**: To log files and directories being monitored
- **Write Access**: To backup destination directories
- **Execute Access**: For running system commands (`df`, `free`, `systemctl`)

### Optional Dependencies

While all scripts use Python standard library, optional enhancements are available:

```bash
pip install -r requirements.txt  # Installs optional packages
```

---

## Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/Kyle-Nye/sysadmin-automation-suite.git
cd sysadmin-automation-suite
```

### Step 2: Install Python Dependencies (Optional)

```bash
# For basic functionality (no external packages required)
python3 --version  # Verify Python 3.6+

# For enhanced features (optional)
pip install -r requirements.txt
```

### Step 3: Set Execute Permissions

```bash
# Make bash scripts executable
chmod +x scripts/bash/*.sh

# Make Python scripts executable (optional)
chmod +x scripts/python/*.py
```

### Step 4: Verify Installation

```bash
# Test log analyzer with sample data
python3 scripts/python/log_analyzer.py --file data/sample.log

# Test server health check
./scripts/bash/server_health.sh
```

---

## Usage Guide

### 1. Log Analyzer

**Purpose**: Parse system logs (Syslog/Apache format) and generate statistical reports.

#### Basic Usage

```bash
python3 scripts/python/log_analyzer.py --file /path/to/logfile.log
```

#### Advanced Options

```bash
# Analyze a log file with custom output location
python3 scripts/python/log_analyzer.py \
    --file /var/log/syslog \
    --output /reports/syslog_analysis.json

# Short form
python3 scripts/python/log_analyzer.py -f server.log -o report.json
```

#### Output Description

The script generates:

1. **Console Output**: Formatted tables showing:
   - Log level distribution (INFO, WARN, ERROR, CRITICAL)
   - Top 10 IP addresses
   - HTTP status code summary
   - Total line count and parsing statistics

2. **JSON Report**: Machine-readable analysis file containing:
   - Metadata (source file, timestamp)
   - Complete statistics
   - Error counts by severity level

#### Example Output

```
============================================================
LOG ANALYSIS REPORT
============================================================
File: sample.log
Total Lines: 50
Parsed Lines: 48
Timestamp: 2025-01-15 14:23:45
============================================================

LOG LEVEL DISTRIBUTION:
------------------------------------------------------------
Level           Count      Percentage
------------------------------------------------------------
CRITICAL        2          4.17%
ERROR           5          10.42%
WARN            8          16.67%
INFO            28         58.33%
DEBUG           5          10.42%
```

#### Use Cases

- Daily security log review
- Application error trending
- Web server traffic analysis
- Incident investigation
- Compliance reporting

---

### 2. Backup Rotator

**Purpose**: Automate directory compression and implement retention policies.

#### Basic Usage

```bash
# Create backup with 7-day retention (default)
python3 scripts/python/backup_rotator.py --source /var/www/myapp
```

#### Advanced Options

```bash
# Custom retention period (14 days)
python3 scripts/python/backup_rotator.py \
    --source /etc/nginx \
    --retention 14

# Specify custom backup directory
python3 scripts/python/backup_rotator.py \
    --source /var/www/production \
    --backup-dir /mnt/nfs/backups

# Dry run (preview without executing)
python3 scripts/python/backup_rotator.py \
    --source /data \
    --dry-run

# Rotate existing backups only (skip new backup)
python3 scripts/python/backup_rotator.py \
    --source /data \
    --rotate-only
```

#### How It Works

1. **Backup Creation**:
   - Compresses source directory to `.tar.gz` format
   - Adds timestamp to filename: `dirname_backup_YYYYMMDD_HHMMSS.tar.gz`
   - Displays compression statistics

2. **Retention Policy**:
   - Scans backup directory for old archives
   - Deletes files older than specified retention period
   - Provides summary of deleted/kept files

#### Example Output

```
======================================================================
BACKUP ROTATOR
======================================================================

Creating backup archive...
  Source: /var/www/myapp
  Destination: /var/www/myapp_backups/myapp_backup_20250115_142345.tar.gz

✓ Backup created successfully!
  Original size: 2.34 GB
  Backup size: 856.23 MB
  Compression ratio: 63.4%

Rotating backups (retention: 7 days)...
Cutoff date: 2025-01-08 14:23:45
----------------------------------------------------------------------
Deleting: myapp_backup_20250105_080000.tar.gz
  Age: 10 days | Size: 812.45 MB
Keeping: myapp_backup_20250112_080000.tar.gz
  Age: 3 days | Size: 845.12 MB

Rotation Summary:
  Deleted: 1 file(s) (812.45 MB)
  Kept: 1 file(s)
```

#### Scheduling with Cron

Add to crontab for automated daily backups:

```bash
# Edit crontab
crontab -e

# Add daily backup at 2 AM
0 2 * * * /usr/bin/python3 /opt/scripts/backup_rotator.py --source /var/www --retention 14
```

---

### 3. Server Health Check

**Purpose**: Monitor system resources and verify critical service status.

#### Basic Usage

```bash
./scripts/bash/server_health.sh
```

#### Advanced Options

```bash
# Check custom services
./scripts/bash/server_health.sh --services "nginx docker mysql postgresql"

# View help
./scripts/bash/server_health.sh --help
```

#### Monitoring Checks

The script performs the following diagnostics:

1. **Disk Usage**:
   - Checks all mounted filesystems
   - Alerts if usage exceeds 80%
   - Color-coded output (Green: OK, Yellow: Warning, Red: Critical)

2. **Memory Usage**:
   - Displays total, used, and available RAM
   - Calculates usage percentage
   - Alerts if usage exceeds 85%

3. **System Load**:
   - Shows 1, 5, and 15-minute load averages
   - Calculates load per CPU core
   - Alerts if load exceeds core count

4. **Service Status**:
   - Verifies critical services are running
   - Uses `systemctl` on systemd systems
   - Falls back to `service` or `ps` commands

#### Example Output

```
╔════════════════════════════════════════════════════════════════╗
║              SERVER HEALTH CHECK REPORT                       ║
╚════════════════════════════════════════════════════════════════╝

Hostname: webserver01
Date: 2025-01-15 14:23:45
Uptime: up 15 days, 3 hours, 22 minutes

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
DISK USAGE CHECK
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Filesystem                Size       Used       Avail   Use%  Mounted on
────────────────────────────────────────────────────────────────────────────
/dev/sda1                 50G        35G        15G     70%  /
/dev/sdb1                100G        45G        55G     45%  /var

✓ All filesystems are within acceptable limits

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
MEMORY USAGE CHECK
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
              total        used        free      shared  buff/cache   available
Mem:           16Gi       8.2Gi       2.1Gi       512Mi        5.7Gi        7.1Gi

Memory Usage: 51%
✓ Memory usage is healthy at 51%
```

#### Scheduling Automated Checks

For continuous monitoring, schedule with cron:

```bash
# Run health check every hour and log results
0 * * * * /opt/scripts/server_health.sh >> /var/log/health_check.log 2>&1
```

---

## Troubleshooting

### Common Issues and Resolutions

#### Issue 1: Permission Denied

**Error Message**:
```
ERROR: Permission denied reading: /var/log/syslog
```

**Resolution**:
```bash
# Option 1: Run with sudo
sudo python3 scripts/python/log_analyzer.py --file /var/log/syslog

# Option 2: Add user to appropriate group
sudo usermod -a -G adm $USER
# Log out and back in for group changes to take effect

# Option 3: Adjust file permissions (use with caution)
sudo chmod 644 /var/log/syslog
```

---

#### Issue 2: Script Not Executable

**Error Message**:
```
bash: ./server_health.sh: Permission denied
```

**Resolution**:
```bash
# Add execute permission
chmod +x scripts/bash/server_health.sh

# Or run with bash explicitly
bash scripts/bash/server_health.sh
```

---

#### Issue 3: Python Module Not Found

**Error Message**:
```
ModuleNotFoundError: No module named 'tarfile'
```

**Resolution**:
```bash
# Verify Python version (must be 3.6+)
python3 --version

# If Python version is correct, reinstall Python
sudo apt-get install --reinstall python3  # Ubuntu/Debian
sudo yum reinstall python3                # CentOS/RHEL
```

---

#### Issue 4: No Space Left on Device

**Error Message**:
```
OSError: [Errno 28] No space left on device
```

**Resolution**:
```bash
# Check disk usage
df -h

# Clean up old logs
sudo journalctl --vacuum-time=7d

# Run backup rotator to clean old backups
python3 scripts/python/backup_rotator.py --source /data --rotate-only

# Or manually remove old backups
find /backups -name "*.tar.gz" -mtime +30 -delete
```

---

#### Issue 5: Service Status Check Fails

**Error Message**:
```
systemctl: command not found
```

**Resolution**:

The script automatically falls back to alternative methods, but you can:

```bash
# For non-systemd systems, verify service command exists
which service

# Or check processes directly
ps aux | grep nginx
```

---

#### Issue 6: Invalid Log Format

**Symptom**: Log analyzer reports "No log levels found in file"

**Resolution**:
```bash
# Verify log file format
head -20 /path/to/logfile.log

# The analyzer expects standard formats with level keywords:
# - Syslog: "Jan 15 08:23:45 host service[pid]: [INFO] message"
# - Apache: 'IP - - [timestamp] "request" status size'
# - Generic: Any line containing INFO, WARN, ERROR, CRITICAL, DEBUG

# If using custom format, modify the regex patterns in log_analyzer.py
```

---

## Best Practices

### Security Considerations

1. **Credential Management**:
   - Never commit credentials, API keys, or private keys to version control
   - Use environment variables for sensitive data
   - The `.gitignore` file excludes common credential files

2. **File Permissions**:
   - Backup files may contain sensitive data
   - Set restrictive permissions: `chmod 600 backup.tar.gz`
   - Store backups in encrypted volumes when possible

3. **Log Access**:
   - System logs often contain sensitive information
   - Limit access to authorized personnel only
   - Sanitize logs before sharing or exporting

### Performance Optimization

1. **Large Log Files**:
   - For files >1GB, consider using `grep` pre-filtering
   - Example: `grep ERROR large.log > errors.log` then analyze errors.log

2. **Backup Compression**:
   - `.tar.gz` provides good compression for most data
   - For maximum compression, use `.tar.xz` (modify script)
   - For speed over compression, use `.tar` without compression

3. **Cron Job Timing**:
   - Schedule resource-intensive tasks during off-peak hours
   - Stagger multiple backup jobs to avoid I/O contention
   - Use `nice` and `ionice` for background tasks

### Maintenance Schedule

| Task | Frequency | Command |
|------|-----------|---------|
| Server health check | Hourly | `./server_health.sh` |
| Log analysis | Daily | `log_analyzer.py --file /var/log/syslog` |
| Application backup | Daily | `backup_rotator.py --source /var/www` |
| System backup | Weekly | `backup_rotator.py --source /etc` |
| Backup verification | Monthly | Manual restore test |

---

## Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/new-script`
3. Follow PEP-8 style for Python code
4. Add comprehensive comments explaining complex logic
5. Test thoroughly on multiple Linux distributions
6. Submit a pull request with detailed description

---

## License

This project is licensed under the MIT License. See LICENSE file for details.

---

## Author

**Kyle Nye**
Site Reliability Engineer
[GitHub](https://github.com/Kyle-Nye)

---

## Changelog

### Version 1.0.0 (2025-01-15)
- Initial release
- Log analyzer with regex parsing and JSON export
- Backup rotator with compression and retention policies
- Server health check with disk, memory, and service monitoring
- Comprehensive SOP documentation

---

## Support

For issues, questions, or contributions:
- GitHub Issues: https://github.com/Kyle-Nye/sysadmin-automation-suite/issues
- Documentation: This README (SOP)

---

**Document Control**
- **Version**: 1.0
- **Last Updated**: 2025-01-15
- **Next Review**: 2025-04-15
- **Owner**: Kyle Nye
- **Classification**: Public
