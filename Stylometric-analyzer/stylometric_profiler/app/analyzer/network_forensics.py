import re
import socket
import requests
from typing import Dict, List, Any
from ipwhois import IPWhois
import time

class NetworkForensics:
    """
    Advanced network forensics:
    - IP Geolocation & ISP Tracing
    - Server/ASN Details
    - Header Chain Analysis
    """
    
    def __init__(self):
        # Cache for IP lookups to avoid rate limits
        self.ip_cache = {}
        
    def analyze_headers(self, headers_text: str) -> Dict[str, Any]:
        """
        Deep analysis of email headers to trace the path.
        """
        results = {
            'hops': [],
            'originating_ip': None,
            'originating_country': None,
            'security_checks': {}
        }
        
        # Extract Received headers
        received_headers = re.findall(r'Received:\s*(.*?)(?=\n\S|\Z)', headers_text, re.DOTALL | re.IGNORECASE)
        
        for i, header in enumerate(reversed(received_headers)):
            # Extract IP
            ip_match = re.search(r'\[(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})\]', header)
            if ip_match:
                ip = ip_match.group(1)
                # Skip private IPs
                if not self._is_private_ip(ip):
                    details = self.get_ip_details(ip)
                    results['hops'].append({
                        'hop_num': i + 1,
                        'ip': ip,
                        'details': details,
                        'raw': header.strip()[:100] + '...'
                    })
                    
                    # Assume the first public IP in the reversed list (bottom-up) is the originator
                    if not results['originating_ip']:
                        results['originating_ip'] = ip
                        results['originating_country'] = details.get('country')
        
        # Extract Security Headers
        if 'DKIM-Signature' in headers_text:
            results['security_checks']['dkim'] = 'Present'
        if 'SPF' in headers_text or 'Received-SPF' in headers_text:
            results['security_checks']['spf'] = 'Present'
        if 'DMARC' in headers_text:
            results['security_checks']['dmarc'] = 'Present'
            
        return results

    def get_ip_details(self, ip: str) -> Dict[str, Any]:
        """
        Get geolocation and ASN details for an IP.
        Uses ip-api.com (free tier) and ipwhois.
        """
        if ip in self.ip_cache:
            return self.ip_cache[ip]
        
        details = {
            'ip': ip,
            'country': 'Unknown',
            'city': 'Unknown',
            'isp': 'Unknown',
            'asn': 'Unknown',
            'org': 'Unknown'
        }
        
        try:
            # 1. Geolocation (ip-api.com)
            response = requests.get(f'http://ip-api.com/json/{ip}', timeout=5)
            if response.status_code == 200:
                data = response.json()
                if data['status'] == 'success':
                    details['country'] = data.get('country')
                    details['city'] = data.get('city')
                    details['isp'] = data.get('isp')
                    details['org'] = data.get('org')
                    details['lat'] = data.get('lat')
                    details['lon'] = data.get('lon')
            
            # 2. ASN/Whois (ipwhois) - Optional, can be slow
            # try:
            #     obj = IPWhois(ip)
            #     whois_data = obj.lookup_rdap(depth=1)
            #     details['asn'] = whois_data.get('asn')
            #     details['asn_desc'] = whois_data.get('asn_description')
            # except Exception:
            #     pass
                
        except Exception as e:
            print(f"Error looking up IP {ip}: {e}")
            
        self.ip_cache[ip] = details
        time.sleep(0.5) # Respect rate limits
        return details

    def _is_private_ip(self, ip: str) -> bool:
        """Check if IP is private/local."""
        parts = [int(p) for p in ip.split('.')]
        if parts[0] == 10: return True
        if parts[0] == 172 and 16 <= parts[1] <= 31: return True
        if parts[0] == 192 and parts[1] == 168: return True
        if parts[0] == 127: return True
        return False
