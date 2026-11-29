#!/usr/bin/env python3
"""
simple_port_scanner.py — An interactive, multithreaded TCP port scanner.

Asks the user for a target (IP or hostname) and a port range,
then checks each port to see if it's open — using multiple threads
in parallel so large ranges don't take forever.
"""

import socket
import re
import threading
from queue import Queue

# Regex to recognize an IPv4 address, e.g. 192.168.1.1
ip_pattern = re.compile(r"^(?:[0-9]{1,3}\.){3}[0-9]{1,3}$")

# Regex to recognize a port range, e.g. 20-100
port_range_pattern = re.compile(r"^([0-9]{1,5})-([0-9]{1,5})$")

# Shared list of open ports, and a lock to keep printing clean across threads
open_ports = []
results_lock = threading.Lock()


def get_target():
    """Ask the user for a target IP or hostname, and resolve it to an IP."""
    while True:
        target = input("Enter the target IP or hostname: ").strip()
        if ip_pattern.match(target):
            return target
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


def get_thread_count():
    """Ask the user how many threads to use, with a sensible default."""
    raw = input("Number of threads to use (press Enter for default 100): ").strip()
    if not raw:
        return 100
    try:
        count = int(raw)
        return count if count > 0 else 100
    except ValueError:
        return 100


def scan_port(target, port, timeout=0.5):
    """Try to connect to a single port. Return True if it's open."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        try:
            sock.connect((target, port))
            return True
        except (socket.timeout, ConnectionRefusedError, OSError):
            return False


def worker(q, target):
    """Pull ports off the shared queue and scan them until the queue signals stop."""
    while True:
        port = q.get()
        if port is None:
            q.task_done()
            break
        if scan_port(target, port):
            with results_lock:
                open_ports.append(port)
                print(f"[+] Port {port} is open")
        q.task_done()


def main():
    print("=== Simple Python Port Scanner (multithreaded) ===\n")

    target = get_target()
    start_port, end_port = get_port_range()
    thread_count = get_thread_count()

    total_ports = end_port - start_port + 1
    thread_count = min(thread_count, total_ports)

    print(f"\nScanning {target} from port {start_port} to {end_port} using {thread_count} threads...\n")

    q = Queue()
    threads = []

    # Start the worker threads — they immediately start waiting on the queue
    for _ in range(thread_count):
        t = threading.Thread(target=worker, args=(q, target))
        t.start()
        threads.append(t)

    # Hand out all the ports to be scanned
    for port in range(start_port, end_port + 1):
        q.put(port)

    # Wait until every port has actually been processed
    q.join()

    # Tell each thread to stop, then wait for them to actually exit
    for _ in threads:
        q.put(None)
    for t in threads:
        t.join()

    print("\n--- Scan complete ---")
    if open_ports:
        print(f"Open ports on {target}: {sorted(open_ports)}")
    else:
        print(f"No open ports found on {target} in range {start_port}-{end_port}.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nScan interrupted by user.")
