# Simple Port Scanner

An interactive, beginner-friendly TCP port scanner written in pure Python (standard library only).

Unlike a CLI-flag-based scanner, this version prompts you directly for a target and port range when you run it — no arguments to remember.

## Features
- Accepts either a raw IP address or a hostname (resolves it automatically)
- Validates input format before scanning (IP regex, port range regex)
- Scans a user-specified port range and reports which ports are open
- **Multithreaded** — configurable thread count for fast scans on large ranges
- **Service detection** — labels common open ports (SSH, HTTP, FTP, etc.) by name
- **Banner grabbing** (optional) — reads the first line a service sends back, when available
- **Configurable timeout** — set how long to wait per port before giving up
- **Save results to a .txt file** (optional) — target, scan range, timestamp, and all open ports with service/banner info

## Usage

```bash
python3 simple_port_scanner.py
```

You'll be prompted for:
1. **Target** — an IP address (e.g. `45.33.32.156`) or hostname (e.g. `scanme.nmap.org`)
2. **Port range** — in the form `start-end` (e.g. `1-1024`)
3. **Thread count** — press Enter for the default (100)
4. **Timeout** — per-port connection timeout in seconds, press Enter for the default (0.5)
5. **Banner grabbing** — y/N, whether to attempt reading a service banner on open ports
6. **Save to file** — y/N, whether to save results to a `.txt` file

Example session:
```
=== Simple Python Port Scanner (multithreaded) ===

Enter the target IP or hostname: scanme.nmap.org
Resolved scanme.nmap.org -> 45.33.32.156
Enter port range (e.g. 1-1024): 1-100
Number of threads to use (press Enter for default 100):
Connection timeout in seconds (press Enter for default 0.5):
Attempt banner grabbing on open ports? (y/N): y
Save results to a .txt file? (y/N): y
Enter filename (press Enter for 'scan_results.txt'):

Scanning 45.33.32.156 from port 1 to 100 using 100 threads (timeout 0.5s)...

[+] Port 22 is open   (SSH) — SSH-2.0-OpenSSH_6.6.1p1
[+] Port 80 is open   (HTTP)

--- Scan complete ---
Open ports on 45.33.32.156: [22, 80]
Results saved to scan_results.txt
```

## Limitations (by design)

This is a learning-focused scanner, kept intentionally simple:
- **No CLI arguments** — interactive prompts only, so it can't be scripted or piped into other tools
- **Basic service detection** — matches against a small built-in list of well-known ports, not a full fingerprinting database
- **No OS detection, NSE-style scripts, or SYN scanning** — those are the kinds of things a tool like Nmap handles; this project is meant to teach the underlying socket/threading concepts, not replace it

These are natural next features to add if you want to keep extending it.

## Disclaimer

Only scan systems you own or have explicit permission to test. Unauthorized port scanning may violate laws in your jurisdiction. `scanme.nmap.org` is Nmap's official test target and is safe/legal to scan.

## Pushing to GitHub

```bash
git init
git add simple_port_scanner.py README.md
git commit -m "Initial commit: simple interactive TCP port scanner"
git branch -M main
git remote add origin https://github.com/<your-username>/<repo-name>.git
git push -u origin main
```
