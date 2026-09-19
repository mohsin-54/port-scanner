#!/usr/bin/env python3
"""
simple_port_scanner.py — An interactive TCP port scanner.

Asks the user for a target (IP or hostname) and a port range,
then checks each port one by one to see if it's open.

Note: This version scans sequentially (no threading), so large
port ranges will be slow. That's intentional — it's meant to be
simple and easy to follow line by line.
"""

import socket
import re

# Regex to recognize an IPv4 address, e.g. 192.168.1.1
ip_pattern = re.compile(r"^(?:[0-9]{1,3}\.){3}[0-9]{1,3}$")

# Regex to recognize a port range, e.g. 20-100
port_range_pattern = re.compile(r"^([0-9]{1,5})-([0-9]{1,5})$")


def get_target():
    """Ask the user for a target IP or hostname, and resolve it to an IP."""
    while True:
        target = input("Enter the target IP or hostname: ").strip()
        if ip_pattern.match(target):
            return target
        # Not a raw IP — try to resolve it as a hostname
        try:
            resolved_ip = socket.gethostbyname(target)
            print(f"Resolved {target} -> {resolved_ip}")
            return resolved_ip
        except socket.gaierror:
            print(f"'{target}' is not a valid IP address or resolvable hostname. Try again.")


def get_port_range():
    """Ask the user for a port range in the form start-end, e.g. 1-1024."""
    while True:
        port_range = input("Enter port range (e.g. 1-1024): ").strip().replace(" ", "")
        match = port_range_pattern.match(port_range)
        if match:
            start, end = int(match.group(1)), int(match.group(2))
            if 0 < start <= end <= 65535:
                return start, end
        print("Invalid range. Use the format <start>-<end>, e.g. 20-100 (max 65535).")


def scan_port(target, port, timeout=0.5):
    """Try to connect to a single port. Return True if it's open."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        try:
            sock.connect((target, port))
            return True
        except (socket.timeout, ConnectionRefusedError, OSError):
            return False


def main():
    print("=== Simple Python Port Scanner ===\n")

    target = get_target()
    start_port, end_port = get_port_range()

    print(f"\nScanning {target} from port {start_port} to {end_port}...\n")

    open_ports = []
    for port in range(start_port, end_port + 1):
        if scan_port(target, port):
            open_ports.append(port)
            print(f"[+] Port {port} is open")

    print("\n--- Scan complete ---")
    if open_ports:
        print(f"Open ports on {target}: {open_ports}")
    else:
        print(f"No open ports found on {target} in range {start_port}-{end_port}.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nScan interrupted by user.")
