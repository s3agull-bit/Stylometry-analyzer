import mailparser
import re

class HeaderAnalyzer:
    def __init__(self, header_text: str):
        self.header_text = header_text
        self.parsed = None

    def analyze(self) -> dict:
        try:
            self.parsed = mailparser.parse_from_string(self.header_text)
        except Exception as e:
            return {"error": f"Failed to parse headers: {str(e)}"}

        results = {
            "from": self.parsed.from_,
            "to": self.parsed.to,
            "subject": self.parsed.subject,
            "date": str(self.parsed.date),
            "received_chain": self.parsed.received,
            "user_agent": self.parsed.headers.get('user-agent') or self.parsed.headers.get('x-mailer'),
            "originating_ip": self._extract_originating_ip(self.parsed.received)
        }
        return results

    def _extract_originating_ip(self, received_chain):
        # Heuristic to find the first IP in the received chain
        # This is a simplification; real forensic analysis is more complex
        if not received_chain:
            return None
        
        # Usually the last item in the list is the first hop (bottom-up)
        # But mail-parser structure might vary.
        # Let's look for IPs in the 'from' or 'received' fields of the last entry
        try:
            last_hop = received_chain[-1]
            # Simple regex for IPv4
            ip_match = re.search(r'\b(?:\d{1,3}\.){3}\d{1,3}\b', str(last_hop))
            if ip_match:
                return ip_match.group(0)
        except:
            pass
        return None
