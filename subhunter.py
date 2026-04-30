#!/usr/bin/env python3
"""
SubHunter - Subdomain Enumeration Tool
Author: Sohansrsohag
GitHub: https://github.com/Sohansrsohag/SubHunter
"""

import socket
import sys
import os
import datetime
import threading
from queue import Queue

class Colors:
    RED    = '\033[91m'
    GREEN  = '\033[92m'
    YELLOW = '\033[93m'
    CYAN   = '\033[96m'
    BOLD   = '\033[1m'
    RESET  = '\033[0m'

found_subdomains = []
lock = threading.Lock()
queue = Queue()

def print_banner():
    print(f"""
{Colors.CYAN}{Colors.BOLD}
  ____  _   _ ____  _   _ _   _ _   _ _____ _____ ____  
 / ___|| | | | __ )| | | | | | | \ | |_   _| ____|  _ \ 
 \___ \| | | |  _ \| |_| | | | |  \| | | | |  _| | |_) |
  ___) | |_| | |_) |  _  | |_| | |\  | | | | |___|  _ < 
 |____/ \___/|____/|_| |_|\___/|_| \_| |_| |_____|_| \_\\
{Colors.RESET}
{Colors.YELLOW}  Subdomain Enumeration Tool v1.0 | By: Sohansrsohag
  For Educational Use Only
{Colors.RESET}""")

def check_subdomain(domain, subdomain):
    full_domain = f"{subdomain}.{domain}"
    try:
        ip = socket.gethostbyname(full_domain)
        with lock:
            found_subdomains.append((full_domain, ip))
            print(f"{Colors.GREEN}[+] FOUND: {full_domain:<40} IP: {ip}{Colors.RESET}")
    except socket.gaierror:
        pass

def worker(domain):
    while not queue.empty():
        subdomain = queue.get()
        check_subdomain(domain, subdomain)
        queue.task_done()

def load_wordlist(path):
    if not os.path.exists(path):
        print(f"{Colors.RED}[-] Wordlist not found: {path}{Colors.RESET}")
        sys.exit(1)
    with open(path, 'r') as f:
        return [line.strip() for line in f if line.strip()]

def save_results(domain):
    if not found_subdomains:
        return
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"results_{domain}_{timestamp}.txt"
    with open(filename, 'w') as f:
        f.write(f"SubHunter Results\nTarget: {domain}\n{'='*50}\n")
        for sub, ip in found_subdomains:
            f.write(f"{sub} -> {ip}\n")
    print(f"{Colors.CYAN}[*] Saved to: {filename}{Colors.RESET}")

def main():
    print_banner()
    if len(sys.argv) < 2:
        print(f"{Colors.YELLOW}Usage:   python3 subhunter.py <domain>{Colors.RESET}")
        print(f"{Colors.YELLOW}Example: python3 subhunter.py google.com{Colors.RESET}")
        sys.exit(1)

    domain = sys.argv[1].replace("https://","").replace("http://","").strip("/")
    wordlist_path = "wordlist.txt"
    num_threads = 10

    print(f"{Colors.CYAN}[*] Target  : {Colors.BOLD}{domain}{Colors.RESET}")
    print(f"{Colors.CYAN}[*] Threads : {num_threads}{Colors.RESET}")

    wordlist = load_wordlist(wordlist_path)
    print(f"{Colors.CYAN}[*] Loaded  : {len(wordlist)} subdomains{Colors.RESET}")
    print(f"{Colors.YELLOW}[!] Scanning...{Colors.RESET}\n")

    for word in wordlist:
        queue.put(word)

    threads = []
    for _ in range(num_threads):
        t = threading.Thread(target=worker, args=(domain,))
        t.daemon = True
        t.start()
        threads.append(t)

    queue.join()

    print(f"\n{Colors.YELLOW}{'='*50}{Colors.RESET}")
    print(f"{Colors.CYAN}[*] Checked : {len(wordlist)} subdomains{Colors.RESET}")
    print(f"{Colors.GREEN}[+] Found   : {len(found_subdomains)} subdomain(s){Colors.RESET}")

    if found_subdomains:
        save_results(domain)

    print(f"\n{Colors.GREEN}{Colors.BOLD}[✓] Scan Complete!{Colors.RESET}\n")

if __name__ == "__main__":
    main()
