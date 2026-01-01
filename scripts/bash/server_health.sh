#!/bin/bash
################################################################################
# Server Health Check Script
################################################################################
# Purpose: Automated system diagnostics for Linux servers
# Author: Kyle Nye
# Description: Checks disk usage, memory, and critical services
# Usage: ./server_health.sh [--services "service1 service2 service3"]
################################################################################

# Color codes for output formatting
readonly RED='\033[0;31m'
readonly GREEN='\033[0;32m'
readonly YELLOW='\033[1;33m'
readonly BLUE='\033[0;34m'
readonly NC='\033[0m' # No Color
readonly BOLD='\033[1m'

# Thresholds
readonly DISK_THRESHOLD=80
readonly MEMORY_THRESHOLD=85

# Default critical services to check
DEFAULT_SERVICES=("sshd" "cron")

# Parse command line arguments
CUSTOM_SERVICES=()
while [[ $# -gt 0 ]]; do
    case $1 in
        --services)
            IFS=' ' read -ra CUSTOM_SERVICES <<< "$2"
            shift 2
            ;;
        -h|--help)
            echo "Usage: $0 [--services \"service1 service2 service3\"]"
            echo ""
            echo "Options:"
            echo "  --services    Specify custom services to check (space-separated)"
            echo "  -h, --help    Show this help message"
            echo ""
            echo "Examples:"
            echo "  $0"
            echo "  $0 --services \"nginx docker mysql\""
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            echo "Use -h or --help for usage information"
            exit 1
            ;;
    esac
done

# Use custom services if provided, otherwise use defaults
if [ ${#CUSTOM_SERVICES[@]} -gt 0 ]; then
    SERVICES_TO_CHECK=("${CUSTOM_SERVICES[@]}")
else
    SERVICES_TO_CHECK=("${DEFAULT_SERVICES[@]}")
fi

################################################################################
# Function: print_header
# Description: Prints a formatted section header
################################################################################
print_header() {
    local title="$1"
    echo ""
    echo -e "${BOLD}${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BOLD}${BLUE}${title}${NC}"
    echo -e "${BOLD}${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
}

################################################################################
# Function: check_disk_usage
# Description: Monitors disk usage and alerts if above threshold
################################################################################
check_disk_usage() {
    print_header "DISK USAGE CHECK"

    local alert_triggered=0

    # Get disk usage for all mounted filesystems
    # Using df -h for human-readable output and df -P for parseable format
    while IFS= read -r line; do
        # Skip header line
        if [[ "$line" == Filesystem* ]]; then
            printf "%-30s %10s %10s %10s %6s %s\n" "Filesystem" "Size" "Used" "Avail" "Use%" "Mounted on"
            echo "────────────────────────────────────────────────────────────────────────────"
            continue
        fi

        # Parse df output
        filesystem=$(echo "$line" | awk '{print $1}')
        size=$(echo "$line" | awk '{print $2}')
        used=$(echo "$line" | awk '{print $3}')
        avail=$(echo "$line" | awk '{print $4}')
        use_percent=$(echo "$line" | awk '{print $5}' | sed 's/%//')
        mount_point=$(echo "$line" | awk '{print $6}')

        # Color code based on usage
        if [ "$use_percent" -ge "$DISK_THRESHOLD" ]; then
            printf "${RED}%-30s %10s %10s %10s %5s%% %s${NC}\n" \
                "$filesystem" "$size" "$used" "$avail" "$use_percent" "$mount_point"
            alert_triggered=1
        elif [ "$use_percent" -ge 70 ]; then
            printf "${YELLOW}%-30s %10s %10s %10s %5s%% %s${NC}\n" \
                "$filesystem" "$size" "$used" "$avail" "$use_percent" "$mount_point"
        else
            printf "${GREEN}%-30s %10s %10s %10s %5s%% %s${NC}\n" \
                "$filesystem" "$size" "$used" "$avail" "$use_percent" "$mount_point"
        fi
    done < <(df -h | grep -vE '^tmpfs|^udev|^devtmpfs')

    echo ""
    if [ $alert_triggered -eq 1 ]; then
        echo -e "${RED}⚠ WARNING: One or more filesystems exceed ${DISK_THRESHOLD}% usage${NC}"
    else
        echo -e "${GREEN}✓ All filesystems are within acceptable limits${NC}"
    fi
}

################################################################################
# Function: check_memory_usage
# Description: Displays memory statistics and alerts if usage is high
################################################################################
check_memory_usage() {
    print_header "MEMORY USAGE CHECK"

    # Get memory info from /proc/meminfo or free command
    if command -v free &> /dev/null; then
        # Modern approach using free command
        local mem_info=$(free -h)
        echo "$mem_info"

        # Calculate memory usage percentage
        # Using free -m for easier parsing (megabytes)
        local total_mem=$(free -m | awk 'NR==2 {print $2}')
        local used_mem=$(free -m | awk 'NR==2 {print $3}')
        local free_mem=$(free -m | awk 'NR==2 {print $4}')
        local available_mem=$(free -m | awk 'NR==2 {print $7}')

        # Calculate percentage (used / total * 100)
        local mem_percent=$(awk "BEGIN {printf \"%.0f\", ($used_mem/$total_mem)*100}")

        echo ""
        echo "Memory Usage: ${mem_percent}%"

        if [ "$mem_percent" -ge "$MEMORY_THRESHOLD" ]; then
            echo -e "${RED}⚠ WARNING: Memory usage is at ${mem_percent}% (threshold: ${MEMORY_THRESHOLD}%)${NC}"
        elif [ "$mem_percent" -ge 70 ]; then
            echo -e "${YELLOW}⚡ CAUTION: Memory usage is at ${mem_percent}%${NC}"
        else
            echo -e "${GREEN}✓ Memory usage is healthy at ${mem_percent}%${NC}"
        fi
    else
        echo -e "${YELLOW}⚠ 'free' command not available, skipping detailed memory check${NC}"
    fi
}

################################################################################
# Function: check_services
# Description: Verifies if critical services are running
################################################################################
check_services() {
    print_header "SERVICE STATUS CHECK"

    local all_services_ok=1

    echo "Checking critical services..."
    echo ""
    printf "%-30s %s\n" "Service Name" "Status"
    echo "────────────────────────────────────────────────────────────"

    for service in "${SERVICES_TO_CHECK[@]}"; do
        # Check if systemctl is available (systemd systems)
        if command -v systemctl &> /dev/null; then
            # Using systemctl to check service status
            if systemctl is-active --quiet "$service" 2>/dev/null; then
                printf "${GREEN}%-30s [RUNNING]${NC}\n" "$service"
            else
                printf "${RED}%-30s [STOPPED/NOT FOUND]${NC}\n" "$service"
                all_services_ok=0
            fi
        # Fallback to service command for older systems
        elif command -v service &> /dev/null; then
            if service "$service" status &> /dev/null; then
                printf "${GREEN}%-30s [RUNNING]${NC}\n" "$service"
            else
                printf "${RED}%-30s [STOPPED/NOT FOUND]${NC}\n" "$service"
                all_services_ok=0
            fi
        else
            # Check if process is running using ps
            if ps aux | grep -v grep | grep -q "$service"; then
                printf "${GREEN}%-30s [RUNNING]${NC}\n" "$service"
            else
                printf "${RED}%-30s [STOPPED/NOT FOUND]${NC}\n" "$service"
                all_services_ok=0
            fi
        fi
    done

    echo ""
    if [ $all_services_ok -eq 1 ]; then
        echo -e "${GREEN}✓ All monitored services are running${NC}"
    else
        echo -e "${RED}⚠ WARNING: Some services are not running${NC}"
    fi
}

################################################################################
# Function: check_load_average
# Description: Displays system load average
################################################################################
check_load_average() {
    print_header "SYSTEM LOAD AVERAGE"

    # Get load average from uptime or /proc/loadavg
    if [ -f /proc/loadavg ]; then
        local load_avg=$(cat /proc/loadavg)
        local load_1min=$(echo "$load_avg" | awk '{print $1}')
        local load_5min=$(echo "$load_avg" | awk '{print $2}')
        local load_15min=$(echo "$load_avg" | awk '{print $3}')

        echo "1 min:  $load_1min"
        echo "5 min:  $load_5min"
        echo "15 min: $load_15min"

        # Get number of CPU cores
        local cpu_cores=$(nproc 2>/dev/null || grep -c ^processor /proc/cpuinfo)
        echo ""
        echo "CPU Cores: $cpu_cores"

        # Calculate load per core
        local load_per_core=$(awk "BEGIN {printf \"%.2f\", $load_1min/$cpu_cores}")
        echo "Load per core: $load_per_core"

        # Alert if load is high (load average > number of cores)
        if (( $(awk "BEGIN {print ($load_1min > $cpu_cores)}") )); then
            echo -e "${RED}⚠ WARNING: System load is high${NC}"
        else
            echo -e "${GREEN}✓ System load is normal${NC}"
        fi
    else
        echo -e "${YELLOW}⚠ Load average information not available${NC}"
    fi
}

################################################################################
# Main Execution
################################################################################
main() {
    clear
    echo -e "${BOLD}${BLUE}"
    echo "╔════════════════════════════════════════════════════════════════╗"
    echo "║              SERVER HEALTH CHECK REPORT                       ║"
    echo "╚════════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo "Hostname: $(hostname)"
    echo "Date: $(date '+%Y-%m-%d %H:%M:%S')"
    echo "Uptime: $(uptime -p 2>/dev/null || uptime)"

    # Run all checks
    check_disk_usage
    check_memory_usage
    check_load_average
    check_services

    # Final summary
    print_header "HEALTH CHECK COMPLETE"
    echo -e "${GREEN}✓ System diagnostics completed${NC}"
    echo ""
}

# Execute main function
main
