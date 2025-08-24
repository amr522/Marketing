"""
Claude API Client for Marketing Automation
"""

import os
import json
from typing import Dict, List, Optional, Any
from anthropic import Anthropic
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class ClaudeClient:
    """Client for interacting with Claude API"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Claude client
        
        Args:
            api_key: Anthropic API key. If not provided, will look for ANTHROPIC_API_KEY env var
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("API key is required. Set ANTHROPIC_API_KEY environment variable or pass api_key parameter.")
        
        self.client = Anthropic(api_key=self.api_key)
    
    def generate_content(self, 
                        prompt: str, 
                        model: str = "claude-3-sonnet-20240229",
                        max_tokens: int = 4000,
                        temperature: float = 0.7) -> str:
        """
        Generate content using Claude
        
        Args:
            prompt: The prompt to send to Claude
            model: Claude model to use
            max_tokens: Maximum tokens to generate
            temperature: Creativity level (0.0 to 1.0)
            
        Returns:
            Generated content as string
        """
        try:
            response = self.client.messages.create(
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text
        except Exception as e:
            print(f"Error generating content: {e}")
            return ""
    
    def generate_marketing_copy(self, 
                              product_description: str,
                              target_audience: str,
                              tone: str = "professional") -> Dict[str, str]:
        """
        Generate marketing copy for a product
        
        Args:
            product_description: Description of the product/service
            target_audience: Target audience description
            tone: Desired tone (professional, casual, friendly, etc.)
            
        Returns:
            Dictionary with different types of marketing copy
        """
        prompt = f"""
        Create marketing copy for the following product/service:
        
        Product/Service: {product_description}
        Target Audience: {target_audience}
        Tone: {tone}
        
        Please provide:
        1. A compelling headline (max 60 characters)
        2. A short description (max 150 characters)
        3. A detailed description (max 500 characters)
        4. 3-5 key benefits
        5. A call-to-action
        
        Format the response as JSON with keys: headline, short_desc, detailed_desc, benefits, cta
        """
        
        response = self.generate_content(prompt, temperature=0.8)
        
        try:
            # Try to parse JSON response
            return json.loads(response)
        except json.JSONDecodeError:
            # If JSON parsing fails, return structured text
            return {
                "headline": "Generated Marketing Copy",
                "short_desc": response[:150],
                "detailed_desc": response[:500],
                "benefits": ["Benefit 1", "Benefit 2", "Benefit 3"],
                "cta": "Learn More"
            }
    
    def analyze_campaign_performance(self, 
                                   campaign_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze marketing campaign performance data
        
        Args:
            campaign_data: List of campaign performance metrics
            
        Returns:
            Analysis results
        """
        # Convert data to string for Claude
        data_str = json.dumps(campaign_data, indent=2)
        
        prompt = f"""
        Analyze the following marketing campaign performance data and provide insights:
        
        {data_str}
        
        Please provide:
        1. Key performance indicators
        2. Areas of success
        3. Areas for improvement
        4. Recommendations for optimization
        5. Overall campaign score (1-10)
        
        Format as JSON with keys: kpis, successes, improvements, recommendations, score
        """
        
        response = self.generate_content(prompt, temperature=0.3)
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                "kpis": ["Unable to parse response"],
                "successes": ["Analysis completed"],
                "improvements": ["Check data format"],
                "recommendations": ["Review input data"],
                "score": 5
            }

# Example usage
if __name__ == "__main__":
    # Initialize client
    client = ClaudeClient()
    
    # Example: Generate marketing copy
    copy = client.generate_marketing_copy(
        product_description="AI-powered marketing automation platform",
        target_audience="Small to medium businesses looking to scale their marketing efforts",
        tone="professional"
    )
    
    print("Generated Marketing Copy:")
    print(json.dumps(copy, indent=2))
