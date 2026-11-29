#!/usr/bin/env python3
"""
simple_port_scanner.py — An interactive, multithreaded TCP port scanner
with service detection, banner grabbing, and results saved to a file.

Asks the user for a target (IP or hostname), a port range, thread count,
and timeout, then checks each port to see if it's open — using multiple
threads in parallel so large ranges don't take forever.
"""

import socket
import re
import threading
from datetime import datetime
from queue import Queue

# Regex to recognize an IPv4 address, e.g. 192.168.1.1
ip_pattern = re.compile(r"^(?:[0-9]{1,3}\.){3}[0-9]{1,3}$")

# Regex to recognize a port range, e.g. 20-100
port_range_pattern = re.compile(r"^([0-9]{1,5})-([0-9]{1,5})$")

# Well-known ports, used to label open ports with a likely service name
COMMON_SERVICES = {
    21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
    80: "HTTP", 110: "POP3", 143: "IMAP", 443: "HTTPS", 445: "SMB",
    3306: "MySQL", 3389: "RDP", 5432: "PostgreSQL", 8080: "HTTP-Alt",
}

# Shared list of results, and a lock to keep printing clean across threads
open_ports = []  # each entry: {"port": int, "service": str, "banner": str}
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


def get_timeout():
    """Ask the user for a per-port connection timeout, with a sensible default."""
    raw = input("Connection timeout in seconds (press Enter for default 0.5): ").strip()
    if not raw:
        return 0.5
    try:
        value = float(raw)
        return value if value > 0 else 0.5
    except ValueError:
        return 0.5


def get_banner_choice():
    """Ask whether the user wants to attempt banner grabbing on open ports."""
    raw = input("Attempt banner grabbing on open ports? (y/N): ").strip().lower()
    return raw == "y"


def get_output_file():
    """Ask whether to save results to a text file, and get a filename if so."""
    raw = input("Save results to a .txt file? (y/N): ").strip().lower()
    if raw != "y":
        return None
    filename = input("Enter filename (press Enter for 'scan_results.txt'): ").strip()
    return filename if filename else "scan_results.txt"


def grab_banner(sock):
    """Try to read a short banner from an already-open socket."""
    try:
        sock.settimeout(1.0)
        banner = sock.recv(1024)
        return banner.decode(errors="ignore").strip().split("\n")[0][:80]
    except (socket.timeout, OSError):
        return ""


def scan_port(target, port, timeout, grab_banners):
    """Try to connect to a single port. Return (is_open, banner)."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        try:
            sock.connect((target, port))
            banner = grab_banner(sock) if grab_banners else ""
            return True, banner
        except (socket.timeout, ConnectionRefusedError, OSError):
            return False, ""


def worker(q, target, timeout, grab_banners):
    """Pull ports off the shared queue and scan them until the queue signals stop."""
    while True:
        port = q.get()
        if port is None:
            q.task_done()
            break

        is_open, banner = scan_port(target, port, timeout, grab_banners)
        if is_open:
            service = COMMON_SERVICES.get(port, "unknown")
            with results_lock:
                open_ports.append({"port": port, "service": service, "banner": banner})
                line = f"[+] Port {port} is open   ({service})"
                if banner:
                    line += f" — {banner}"
                print(line)

        q.task_done()


def save_results(filename, target, start_port, end_port, results):
    """Write the scan results to a plain text file."""
    with open(filename, "w") as f:
        f.write(f"Port scan results for {target}\n")
        f.write(f"Range scanned: {start_port}-{end_port}\n")
        f.write(f"Scanned at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("-" * 40 + "\n")
        if not results:
            f.write("No open ports found.\n")
            return
        for entry in sorted(results, key=lambda r: r["port"]):
            line = f"Port {entry['port']} open ({entry['service']})"
            if entry["banner"]:
                line += f" - {entry['banner']}"
            f.write(line + "\n")


def main():
    print("=== Simple Python Port Scanner (multithreaded) ===\n")

    target = get_target()
    start_port, end_port = get_port_range()
    thread_count = get_thread_count()
    timeout = get_timeout()
    grab_banners = get_banner_choice()
    output_file = get_output_file()

    total_ports = end_port - start_port + 1
    thread_count = min(thread_count, total_ports)

    print(f"\nScanning {target} from port {start_port} to {end_port} "
          f"using {thread_count} threads (timeout {timeout}s)...\n")

    q = Queue()
    threads = []

    # Start the worker threads — they immediately start waiting on the queue
    for _ in range(thread_count):
        t = threading.Thread(target=worker, args=(q, target, timeout, grab_banners))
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
        sorted_ports = sorted(p["port"] for p in open_ports)
        print(f"Open ports on {target}: {sorted_ports}")
    else:
        print(f"No open ports found on {target} in range {start_port}-{end_port}.")

    if output_file:
        save_results(output_file, target, start_port, end_port, open_ports)
        print(f"Results saved to {output_file}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nScan interrupted by user.")
