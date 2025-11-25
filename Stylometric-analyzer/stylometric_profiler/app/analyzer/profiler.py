import json

class AIProfiler:
    def __init__(self, api_key: str = None):
        self.api_key = api_key

    def profile(self, text: str, stylometry_metrics: dict, header_analysis: dict) -> dict:
        """
        Constructs a prompt and calls the LLM (mocked for now).
        """
        prompt = self._construct_prompt(text, stylometry_metrics, header_analysis)
        
        if not self.api_key:
            return self._mock_response()
        
        # TODO: Implement actual LLM call (OpenAI/Gemini)
        # For now, return mock response
        return self._mock_response()

    def _construct_prompt(self, text, metrics, headers):
        return f"""
        Analyze the following text and metadata to profile the author.
        
        Text Content:
        "{text[:2000]}..." # Truncate if too long
        
        Stylometric Metrics:
        {json.dumps(metrics, indent=2)}
        
        Email Headers:
        {json.dumps(headers, indent=2, default=str)}
        
        Task:
        Create a psychological and demographic profile of the author.
        Identify:
        1. Estimated Age Range
        2. Education Level
        3. Native Language / Region
        4. Psychological Traits (Big Five)
        5. Intent (Phishing, Spam, Legitimate, etc.)
        
        Output Format: JSON
        """

    def _mock_response(self):
        return {
            "age_range": "25-35",
            "education": "University Degree (likely Computer Science or related)",
            "native_language": "English (Non-Native likely)",
            "region": "Eastern Europe or Asia (based on timezones/IPs)",
            "psychological_traits": ["Conscientious", "Manipulative", "Urgent"],
            "intent": "Phishing / Social Engineering",
            "confidence": "Medium (Mock Data)"
        }
