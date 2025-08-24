"""
Streamlit Web App for Marketing Automation
"""

import streamlit as st
import json
import os
from datetime import datetime
from claude_client import ClaudeClient
from marketing_automation import MarketingAutomation

# Page configuration
st.set_page_config(
    page_title="Marketing Automation with Claude",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'claude_client' not in st.session_state:
    st.session_state.claude_client = None
if 'marketing_automation' not in st.session_state:
    st.session_state.marketing_automation = None

def initialize_claude():
    """Initialize Claude client with API key"""
    api_key = st.secrets.get("ANTHROPIC_API_KEY") or os.getenv("ANTHROPIC_API_KEY")
    
    if not api_key:
        st.error("Please set your ANTHROPIC_API_KEY in the secrets or environment variables")
        return False
    
    try:
        st.session_state.claude_client = ClaudeClient(api_key)
        st.session_state.marketing_automation = MarketingAutomation(api_key)
        return True
    except Exception as e:
        st.error(f"Error initializing Claude client: {e}")
        return False

def main():
    """Main application"""
    st.title("🚀 Marketing Automation with Claude AI")
    st.markdown("---")
    
    # Sidebar for navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Choose a tool:",
        ["Home", "Content Generation", "Campaign Creation", "Email Sequences", "Landing Pages", "Competitor Analysis", "Content Calendar"]
    )
    
    # Initialize Claude if not already done
    if st.session_state.claude_client is None:
        if not initialize_claude():
            st.stop()
    
    # Page routing
    if page == "Home":
        show_home()
    elif page == "Content Generation":
        show_content_generation()
    elif page == "Campaign Creation":
        show_campaign_creation()
    elif page == "Email Sequences":
        show_email_sequences()
    elif page == "Landing Pages":
        show_landing_pages()
    elif page == "Competitor Analysis":
        show_competitor_analysis()
    elif page == "Content Calendar":
        show_content_calendar()

def show_home():
    """Home page"""
    st.header("Welcome to Marketing Automation")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🎯 What you can do:")
        st.markdown("""
        - **Generate Marketing Copy**: Create compelling headlines, descriptions, and content
        - **Create Social Media Campaigns**: Design complete campaigns for any platform
        - **Build Email Sequences**: Generate email marketing sequences
        - **Design Landing Pages**: Create high-converting landing page copy
        - **Analyze Competitors**: Get insights from competitor content
        - **Plan Content Calendars**: Organize your content strategy
        """)
    
    with col2:
        st.subheader("🚀 Quick Start")
        st.markdown("""
        1. **Set up your API key** in the environment variables
        2. **Choose a tool** from the sidebar
        3. **Fill in your requirements**
        4. **Generate content** with Claude AI
        5. **Download or copy** your results
        """)
        
        if st.button("Test Claude Connection"):
            if st.session_state.claude_client:
                try:
                    response = st.session_state.claude_client.generate_content(
                        "Say 'Hello from Claude!' in a friendly way."
                    )
                    st.success("✅ Claude connection successful!")
                    st.info(response)
                except Exception as e:
                    st.error(f"❌ Connection failed: {e}")

def show_content_generation():
    """Content generation page"""
    st.header("📝 Content Generation")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Product Information")
        product_description = st.text_area(
            "Product/Service Description",
            placeholder="Describe your product or service..."
        )
        
        target_audience = st.text_area(
            "Target Audience",
            placeholder="Describe your target audience..."
        )
        
        tone = st.selectbox(
            "Tone",
            ["professional", "casual", "friendly", "authoritative", "conversational"]
        )
    
    with col2:
        st.subheader("Content Type")
        content_type = st.selectbox(
            "What type of content do you need?",
            ["Marketing Copy", "Social Media Post", "Blog Post", "Ad Copy", "Product Description"]
        )
        
        if st.button("Generate Content"):
            if product_description and target_audience:
                with st.spinner("Generating content with Claude..."):
                    try:
                        copy = st.session_state.claude_client.generate_marketing_copy(
                            product_description=product_description,
                            target_audience=target_audience,
                            tone=tone
                        )
                        
                        st.success("Content generated successfully!")
                        
                        # Display results
                        st.subheader("Generated Content")
                        st.json(copy)
                        
                        # Download button
                        st.download_button(
                            label="Download JSON",
                            data=json.dumps(copy, indent=2),
                            file_name=f"marketing_copy_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
                        
                    except Exception as e:
                        st.error(f"Error generating content: {e}")
            else:
                st.warning("Please fill in all required fields.")

def show_campaign_creation():
    """Campaign creation page"""
    st.header("📢 Social Media Campaign Creation")
    
    col1, col2 = st.columns(2)
    
    with col1:
        campaign_name = st.text_input("Campaign Name")
        platform = st.selectbox(
            "Platform",
            ["twitter", "facebook", "instagram", "linkedin", "tiktok"]
        )
        
        product_description = st.text_area("Product/Service Description")
        target_audience = st.text_area("Target Audience")
    
    with col2:
        if st.button("Create Campaign"):
            if campaign_name and product_description and target_audience:
                with st.spinner("Creating campaign with Claude..."):
                    try:
                        campaign = st.session_state.marketing_automation.create_social_media_campaign(
                            campaign_name=campaign_name,
                            platform=platform,
                            product_info={"description": product_description},
                            target_audience=target_audience
                        )
                        
                        st.success("Campaign created successfully!")
                        st.json(campaign)
                        
                        # Download button
                        st.download_button(
                            label="Download Campaign",
                            data=json.dumps(campaign, indent=2),
                            file_name=f"campaign_{campaign_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
                        
                    except Exception as e:
                        st.error(f"Error creating campaign: {e}")
            else:
                st.warning("Please fill in all required fields.")

def show_email_sequences():
    """Email sequences page"""
    st.header("📧 Email Sequence Generation")
    
    col1, col2 = st.columns(2)
    
    with col1:
        sequence_name = st.text_input("Sequence Name")
        product_description = st.text_area("Product/Service Description")
        target_audience = st.text_area("Target Audience")
        num_emails = st.slider("Number of Emails", 3, 10, 5)
    
    with col2:
        if st.button("Generate Email Sequence"):
            if sequence_name and product_description and target_audience:
                with st.spinner("Generating email sequence..."):
                    try:
                        emails = st.session_state.marketing_automation.generate_email_sequence(
                            sequence_name=sequence_name,
                            product_info={"description": product_description},
                            target_audience=target_audience,
                            num_emails=num_emails
                        )
                        
                        st.success("Email sequence generated successfully!")
                        
                        # Display emails
                        for i, email in enumerate(emails, 1):
                            with st.expander(f"Email {i}: {email.get('subject', 'No subject')}"):
                                st.write(f"**Subject:** {email.get('subject', 'N/A')}")
                                st.write(f"**Preview:** {email.get('preview_text', 'N/A')}")
                                st.write(f"**Body:** {email.get('body', 'N/A')}")
                                st.write(f"**CTA:** {email.get('cta', 'N/A')}")
                        
                        # Download button
                        st.download_button(
                            label="Download Email Sequence",
                            data=json.dumps(emails, indent=2),
                            file_name=f"email_sequence_{sequence_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
                        
                    except Exception as e:
                        st.error(f"Error generating email sequence: {e}")
            else:
                st.warning("Please fill in all required fields.")

def show_landing_pages():
    """Landing pages page"""
    st.header("🏠 Landing Page Copy")
    
    col1, col2 = st.columns(2)
    
    with col1:
        page_name = st.text_input("Landing Page Name")
        product_description = st.text_area("Product/Service Description")
        target_audience = st.text_area("Target Audience")
        conversion_goal = st.text_input("Conversion Goal", placeholder="e.g., Sign up, Purchase, Download")
    
    with col2:
        if st.button("Generate Landing Page Copy"):
            if page_name and product_description and target_audience and conversion_goal:
                with st.spinner("Generating landing page copy..."):
                    try:
                        landing_page = st.session_state.marketing_automation.create_landing_page_copy(
                            page_name=page_name,
                            product_info={"description": product_description},
                            target_audience=target_audience,
                            conversion_goal=conversion_goal
                        )
                        
                        st.success("Landing page copy generated successfully!")
                        st.json(landing_page)
                        
                        # Download button
                        st.download_button(
                            label="Download Landing Page Copy",
                            data=json.dumps(landing_page, indent=2),
                            file_name=f"landing_page_{page_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
                        
                    except Exception as e:
                        st.error(f"Error generating landing page copy: {e}")
            else:
                st.warning("Please fill in all required fields.")

def show_competitor_analysis():
    """Competitor analysis page"""
    st.header("🔍 Competitor Analysis")
    
    competitor_urls = st.text_area(
        "Competitor URLs (one per line)",
        placeholder="https://competitor1.com\nhttps://competitor2.com"
    )
    
    analysis_focus = st.selectbox(
        "Analysis Focus",
        ["content strategy", "messaging", "value propositions", "target audience", "content gaps"]
    )
    
    if st.button("Analyze Competitors"):
        if competitor_urls:
            urls = [url.strip() for url in competitor_urls.split('\n') if url.strip()]
            
            with st.spinner("Analyzing competitors..."):
                try:
                    analysis = st.session_state.marketing_automation.analyze_competitor_content(
                        competitor_urls=urls,
                        analysis_focus=analysis_focus
                    )
                    
                    st.success("Competitor analysis completed!")
                    st.json(analysis)
                    
                    # Download button
                    st.download_button(
                        label="Download Analysis",
                        data=json.dumps(analysis, indent=2),
                        file_name=f"competitor_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )
                    
                except Exception as e:
                    st.error(f"Error analyzing competitors: {e}")
        else:
            st.warning("Please enter competitor URLs.")

def show_content_calendar():
    """Content calendar page"""
    st.header("📅 Content Calendar")
    
    col1, col2 = st.columns(2)
    
    with col1:
        content_themes = st.text_area(
            "Content Themes (one per line)",
            placeholder="AI in Marketing\nDigital Transformation\nCustomer Experience"
        )
        
        duration_weeks = st.slider("Duration (weeks)", 1, 12, 4)
        
        platforms = st.multiselect(
            "Platforms",
            ["twitter", "facebook", "instagram", "linkedin", "tiktok", "blog"],
            default=["twitter", "linkedin", "blog"]
        )
    
    with col2:
        if st.button("Generate Content Calendar"):
            if content_themes and platforms:
                themes = [theme.strip() for theme in content_themes.split('\n') if theme.strip()]
                
                with st.spinner("Generating content calendar..."):
                    try:
                        calendar = st.session_state.marketing_automation.generate_content_calendar(
                            content_themes=themes,
                            duration_weeks=duration_weeks,
                            platforms=platforms
                        )
                        
                        st.success("Content calendar generated successfully!")
                        st.json(calendar)
                        
                        # Download button
                        st.download_button(
                            label="Download Content Calendar",
                            data=json.dumps(calendar, indent=2),
                            file_name=f"content_calendar_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
                        
                    except Exception as e:
                        st.error(f"Error generating content calendar: {e}")
            else:
                st.warning("Please fill in all required fields.")

if __name__ == "__main__":
    main()
