# Simple Port Scanner

An interactive, beginner-friendly TCP port scanner written in pure Python (standard library only).

Unlike a CLI-flag-based scanner, this version prompts you directly for a target and port range when you run it — no arguments to remember.

## Features
- Accepts either a raw IP address or a hostname (resolves it automatically)
- Validates input format before scanning (IP regex, port range regex)
- Scans a user-specified port range and reports which ports are open
- Simple, readable, sequential logic — easy to read top to bottom

## Usage

```bash
python3 simple_port_scanner.py
```

You'll be prompted for:
1. **Target** — an IP address (e.g. `45.33.32.156`) or hostname (e.g. `scanme.nmap.org`)
2. **Port range** — in the form `start-end` (e.g. `1-1024`)

Example session:
```
=== Simple Python Port Scanner ===

Enter the target IP or hostname: scanme.nmap.org
Resolved scanme.nmap.org -> 45.33.32.156
Enter port range (e.g. 1-1024): 1-100

Scanning 45.33.32.156 from port 1 to 100...

[+] Port 22 is open
[+] Port 80 is open

--- Scan complete ---
Open ports on 45.33.32.156: [22, 80]
```

## Limitations (by design)

This is a learning-focused scanner, kept intentionally simple:
- **No multithreading** — scans one port at a time, so large ranges (e.g. `1-65535`) will be slow
- **No banner grabbing** — tells you a port is open, not what service is running on it
- **No CLI arguments or output file** — interactive prompts only, no way to script it or save results

These are natural next features to add once you're comfortable with the base version.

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
