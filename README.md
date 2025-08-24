# Marketing Repository

This repository contains marketing-related materials, campaigns, and assets with AI-powered automation using Claude.

## Overview

This repository is dedicated to managing marketing initiatives, campaigns, and related content with the help of Claude AI for content generation, campaign creation, and marketing automation.

## Features

### 🤖 AI-Powered Marketing Tools
- **Content Generation**: Create compelling marketing copy, headlines, and descriptions
- **Campaign Creation**: Design complete social media campaigns for any platform
- **Email Sequences**: Generate email marketing sequences with proper flow
- **Landing Pages**: Create high-converting landing page copy
- **Competitor Analysis**: Analyze competitor content and strategies
- **Content Calendars**: Plan and organize content strategies

### 🚀 Web Application
- **Streamlit Interface**: User-friendly web app for all marketing tools
- **Real-time Generation**: Instant content creation with Claude AI
- **Export Options**: Download results as JSON files
- **Multi-platform Support**: Works with various social media platforms

## Structure

- `campaigns/` - Marketing campaign materials
- `assets/` - Marketing assets (images, videos, etc.)
- `content/` - Marketing content and copy
- `analytics/` - Marketing analytics and reports
- `templates/` - Reusable marketing templates
- `claude_client.py` - Claude API client for AI integration
- `marketing_automation.py` - Marketing automation tools
- `streamlit_app.py` - Web application interface

## Getting Started

### Prerequisites
1. Python 3.8 or higher
2. Anthropic API key for Claude
3. Required Python packages (see requirements.txt)

### Installation

1. **Clone this repository**
   ```bash
   git clone <repository-url>
   cd Marketing
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up your API key**
   ```bash
   # Copy the example environment file
   cp env_example.txt .env
   
   # Edit .env and add your Anthropic API key
   ANTHROPIC_API_KEY=your_actual_api_key_here
   ```

4. **Run the web application**
   ```bash
   streamlit run streamlit_app.py
   ```

### Using the Command Line Tools

You can also use the tools directly from the command line:

```python
from claude_client import ClaudeClient
from marketing_automation import MarketingAutomation

# Initialize
client = ClaudeClient()
marketing = MarketingAutomation()

# Generate marketing copy
copy = client.generate_marketing_copy(
    product_description="AI-powered marketing automation platform",
    target_audience="Small to medium businesses",
    tone="professional"
)

# Create a social media campaign
campaign = marketing.create_social_media_campaign(
    campaign_name="AI Marketing Launch",
    platform="linkedin",
    product_info={"description": "AI-powered marketing automation platform"},
    target_audience="Marketing professionals"
)
```

## Available Tools

### 1. Content Generation
- Generate marketing copy for any product or service
- Create headlines, descriptions, and benefits
- Customize tone and style
- Export results in JSON format

### 2. Social Media Campaigns
- Design complete campaigns for Twitter, Facebook, Instagram, LinkedIn, TikTok
- Generate post ideas, hashtags, and engagement tactics
- Include posting schedules and success metrics
- Platform-specific optimization

### 3. Email Sequences
- Create email marketing sequences (3-10 emails)
- Build trust and relationship flow
- Address pain points and objections
- Include clear call-to-actions

### 4. Landing Page Copy
- Generate high-converting landing page content
- Create hero headlines, value propositions, and benefits
- Include social proof, features, and FAQ sections
- Optimize for specific conversion goals

### 5. Competitor Analysis
- Analyze competitor websites and content
- Identify messaging themes and strategies
- Find content gaps and opportunities
- Get recommendations for differentiation

### 6. Content Calendar
- Plan content themes and strategies
- Organize content across multiple platforms
- Create posting schedules
- Develop cross-platform strategies

## Configuration

### Environment Variables
- `ANTHROPIC_API_KEY`: Your Anthropic API key (required)
- `OPENAI_API_KEY`: OpenAI API key (optional, for additional features)
- `CONTENT_STORAGE_PATH`: Path for storing generated content
- `ASSETS_STORAGE_PATH`: Path for storing marketing assets

### API Keys
To get your Anthropic API key:
1. Visit [Anthropic Console](https://console.anthropic.com/)
2. Create an account or sign in
3. Generate a new API key
4. Add it to your `.env` file

## Contributing

Please follow the established workflow for adding new marketing materials:

1. Create a new branch for your changes
2. Add your materials to the appropriate directory
3. Update documentation as needed
4. Submit a pull request

## License

[Add your license information here]

## Support

For issues or questions:
1. Check the documentation
2. Review the example usage in the code
3. Create an issue in the repository
4. Contact the development team

## Roadmap

- [ ] Integration with popular marketing platforms (Mailchimp, HubSpot, Buffer)
- [ ] Advanced analytics and reporting
- [ ] A/B testing capabilities
- [ ] Multi-language support
- [ ] Advanced content optimization
- [ ] Integration with CRM systems
