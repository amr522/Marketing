"""
Claude API Client for Marketing Automation
Optimized for Claude Highest Plan Subscription
"""

import os
import json
from typing import Dict, List, Optional, Any
from anthropic import Anthropic
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class ClaudeClient:
    """Client for interacting with Claude API - Optimized for highest plan"""
    
    # Available models with highest plan subscription
    MODELS = {
        "claude-3-5-sonnet-20241022": "Most capable model for complex tasks",
        "claude-3-5-haiku-20241022": "Fastest model for simple tasks",
        "claude-3-opus-20240229": "Most powerful model for advanced reasoning",
        "claude-3-sonnet-20240229": "Balanced model for general use",
        "claude-3-haiku-20240307": "Fast and efficient for quick tasks"
    }
    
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
                        model: str = "claude-3-5-sonnet-20241022",
                        max_tokens: int = 4000,
                        temperature: float = 0.7,
                        system_prompt: str = None) -> str:
        """
        Generate content using Claude with advanced features
        
        Args:
            prompt: The prompt to send to Claude
            model: Claude model to use (defaults to most capable model)
            max_tokens: Maximum tokens to generate
            temperature: Creativity level (0.0 to 1.0)
            system_prompt: Optional system prompt for context
            
        Returns:
            Generated content as string
        """
        try:
            messages = []
            
            # Add system prompt if provided
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            
            messages.append({"role": "user", "content": prompt})
            
            response = self.client.messages.create(
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
                messages=messages
            )
            return response.content[0].text
        except Exception as e:
            print(f"Error generating content: {e}")
            return ""
    
    def generate_marketing_copy(self, 
                              product_description: str,
                              target_audience: str,
                              tone: str = "professional",
                              model: str = "claude-3-5-sonnet-20241022") -> Dict[str, str]:
        """
        Generate marketing copy for a product using advanced Claude model
        
        Args:
            product_description: Description of the product/service
            target_audience: Target audience description
            tone: Desired tone (professional, casual, friendly, etc.)
            model: Claude model to use
            
        Returns:
            Dictionary with different types of marketing copy
        """
        system_prompt = """You are an expert marketing copywriter with deep understanding of consumer psychology, 
        conversion optimization, and brand positioning. You excel at creating compelling, conversion-focused copy 
        that resonates with target audiences and drives action."""
        
        prompt = f"""
        Create high-converting marketing copy for the following product/service:
        
        Product/Service: {product_description}
        Target Audience: {target_audience}
        Tone: {tone}
        
        Please provide:
        1. A compelling headline (max 60 characters) that creates urgency or curiosity
        2. A short description (max 150 characters) that highlights the key benefit
        3. A detailed description (max 500 characters) that addresses pain points and solutions
        4. 3-5 key benefits with emotional and rational appeal
        5. A persuasive call-to-action that creates urgency
        6. 3-5 power words that resonate with the target audience
        7. A unique value proposition that differentiates from competitors
        
        Format the response as JSON with keys: headline, short_desc, detailed_desc, benefits, cta, power_words, value_prop
        """
        
        response = self.generate_content(prompt, model=model, temperature=0.8, system_prompt=system_prompt)
        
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
                "cta": "Learn More",
                "power_words": ["Transform", "Revolutionary", "Exclusive"],
                "value_prop": "Unique value proposition"
            }
    
    def analyze_campaign_performance(self, 
                                   campaign_data: List[Dict[str, Any]],
                                   model: str = "claude-3-5-sonnet-20241022") -> Dict[str, Any]:
        """
        Analyze marketing campaign performance data with advanced insights
        
        Args:
            campaign_data: List of campaign performance metrics
            model: Claude model to use
            
        Returns:
            Analysis results with actionable insights
        """
        system_prompt = """You are a senior marketing analyst with expertise in data analysis, 
        consumer behavior, and marketing optimization. You excel at identifying patterns, 
        uncovering insights, and providing actionable recommendations based on data."""
        
        # Convert data to string for Claude
        data_str = json.dumps(campaign_data, indent=2)
        
        prompt = f"""
        Perform a comprehensive analysis of the following marketing campaign performance data:
        
        {data_str}
        
        Please provide:
        1. Key performance indicators with benchmarks
        2. Areas of success with specific metrics
        3. Areas for improvement with root cause analysis
        4. Data-driven recommendations for optimization
        5. Overall campaign score (1-10) with justification
        6. Predictive insights for future campaigns
        7. ROI analysis and budget optimization suggestions
        8. A/B testing recommendations
        
        Format as JSON with keys: kpis, successes, improvements, recommendations, score, predictions, roi_analysis, ab_testing
        """
        
        response = self.generate_content(prompt, model=model, temperature=0.3, system_prompt=system_prompt)
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                "kpis": ["Unable to parse response"],
                "successes": ["Analysis completed"],
                "improvements": ["Check data format"],
                "recommendations": ["Review input data"],
                "score": 5,
                "predictions": ["Need more data"],
                "roi_analysis": ["Insufficient data"],
                "ab_testing": ["Standard recommendations"]
            }
    
    def create_brand_strategy(self,
                            company_info: Dict[str, str],
                            target_market: str,
                            competitors: List[str],
                            model: str = "claude-3-5-sonnet-20241022") -> Dict[str, Any]:
        """
        Create comprehensive brand strategy using advanced Claude capabilities
        
        Args:
            company_info: Company information and values
            target_market: Target market description
            competitors: List of competitor names
            model: Claude model to use
            
        Returns:
            Complete brand strategy
        """
        system_prompt = """You are a senior brand strategist with expertise in brand positioning, 
        market analysis, and competitive differentiation. You excel at creating comprehensive 
        brand strategies that drive long-term business growth."""
        
        company_str = json.dumps(company_info, indent=2)
        competitors_str = "\n".join(competitors)
        
        prompt = f"""
        Create a comprehensive brand strategy for the following company:
        
        Company Information:
        {company_str}
        
        Target Market: {target_market}
        Competitors: {competitors_str}
        
        Please provide:
        1. Brand positioning statement
        2. Core brand values and personality
        3. Unique value proposition
        4. Brand voice and tone guidelines
        5. Competitive differentiation strategy
        6. Target audience personas (3-5 detailed personas)
        7. Brand messaging framework
        8. Brand touchpoints and customer journey
        9. Brand guidelines and visual identity recommendations
        10. Implementation roadmap and success metrics
        
        Format as JSON with keys: positioning, values, value_prop, voice_tone, differentiation, 
        personas, messaging, touchpoints, guidelines, roadmap
        """
        
        response = self.generate_content(prompt, model=model, temperature=0.6, system_prompt=system_prompt)
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                "positioning": "Brand positioning statement",
                "values": ["Value 1", "Value 2", "Value 3"],
                "value_prop": "Unique value proposition",
                "voice_tone": "Brand voice guidelines",
                "differentiation": "Competitive differentiation",
                "personas": ["Persona 1", "Persona 2"],
                "messaging": "Messaging framework",
                "touchpoints": ["Touchpoint 1", "Touchpoint 2"],
                "guidelines": "Brand guidelines",
                "roadmap": "Implementation roadmap"
            }
    
    def generate_seo_content(self,
                           topic: str,
                           target_keywords: List[str],
                           content_type: str = "blog_post",
                           word_count: int = 1500,
                           model: str = "claude-3-5-sonnet-20241022") -> Dict[str, str]:
        """
        Generate SEO-optimized content using Claude's advanced capabilities
        
        Args:
            topic: Main topic for the content
            target_keywords: List of target keywords
            content_type: Type of content (blog_post, landing_page, product_description)
            word_count: Target word count
            model: Claude model to use
            
        Returns:
            SEO-optimized content with metadata
        """
        system_prompt = """You are an expert SEO content writer with deep knowledge of search engine 
        optimization, content marketing, and user experience. You excel at creating content that 
        ranks well in search engines while providing genuine value to readers."""
        
        keywords_str = ", ".join(target_keywords)
        
        prompt = f"""
        Create SEO-optimized {content_type} content for the following topic:
        
        Topic: {topic}
        Target Keywords: {keywords_str}
        Word Count: {word_count} words
        
        Please provide:
        1. SEO-optimized title (max 60 characters)
        2. Meta description (max 160 characters)
        3. Main content with proper keyword integration
        4. H2 and H3 headings for structure
        5. Internal linking suggestions
        6. Call-to-action recommendations
        7. Related keywords for future content
        8. Content optimization score (1-10)
        
        Format as JSON with keys: title, meta_description, content, headings, internal_links, 
        cta, related_keywords, seo_score
        """
        
        response = self.generate_content(prompt, model=model, temperature=0.7, system_prompt=system_prompt)
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                "title": f"SEO Title for {topic}",
                "meta_description": f"Meta description for {topic}",
                "content": f"SEO-optimized content about {topic}",
                "headings": ["H2 Heading 1", "H2 Heading 2"],
                "internal_links": ["Link 1", "Link 2"],
                "cta": "Call to action",
                "related_keywords": ["Keyword 1", "Keyword 2"],
                "seo_score": 7
            }

# Example usage
if __name__ == "__main__":
    # Initialize client
    client = ClaudeClient()
    
    # Example: Generate marketing copy with advanced model
    copy = client.generate_marketing_copy(
        product_description="AI-powered marketing automation platform with predictive analytics",
        target_audience="Enterprise marketing teams looking to scale their campaigns",
        tone="professional",
        model="claude-3-5-sonnet-20241022"
    )
    
    print("Generated Marketing Copy:")
    print(json.dumps(copy, indent=2))
