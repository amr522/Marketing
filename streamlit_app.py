"""
Streamlit Web App for Marketing Automation
Optimized for Claude Highest Plan Subscription
"""

import streamlit as st
import json
import os
from datetime import datetime
from claude_client import ClaudeClient
from marketing_automation import MarketingAutomation

# Page configuration
st.set_page_config(
    page_title="Marketing Automation with Claude AI",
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

def get_model_selector():
    """Get model selection widget"""
    models = {
        "claude-3-5-sonnet-20241022": "Most capable model for complex tasks",
        "claude-3-5-haiku-20241022": "Fastest model for simple tasks",
        "claude-3-opus-20240229": "Most powerful model for advanced reasoning",
        "claude-3-sonnet-20240229": "Balanced model for general use",
        "claude-3-haiku-20240307": "Fast and efficient for quick tasks"
    }
    
    selected_model = st.selectbox(
        "Choose Claude Model:",
        options=list(models.keys()),
        format_func=lambda x: f"{x} - {models[x]}",
        index=0
    )
    
    return selected_model

def main():
    """Main application"""
    st.title("🚀 Marketing Automation with Claude AI")
    st.markdown("**Optimized for Claude Highest Plan Subscription**")
    st.markdown("---")
    
    # Sidebar for navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Choose a tool:",
        ["Home", "Content Generation", "Campaign Creation", "Email Sequences", "Landing Pages", 
         "Competitor Analysis", "Content Calendar", "Brand Strategy", "SEO Content", "Marketing Automation"]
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
    elif page == "Brand Strategy":
        show_brand_strategy()
    elif page == "SEO Content":
        show_seo_content()
    elif page == "Marketing Automation":
        show_marketing_automation()

def show_home():
    """Home page"""
    st.header("Welcome to Advanced Marketing Automation")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🎯 Advanced Features with Claude Highest Plan:")
        st.markdown("""
        - **🤖 Latest Claude Models**: Access to Claude 3.5 Sonnet, Haiku, and Opus
        - **📊 Advanced Analytics**: Deep insights and predictive analysis
        - **🎨 Brand Strategy**: Comprehensive brand positioning and strategy
        - **🔍 SEO Optimization**: Advanced SEO content creation
        - **⚡ Marketing Automation**: Complete workflow automation
        - **📈 Performance Tracking**: Advanced metrics and optimization
        - **🎯 Behavioral Marketing**: Personalized and targeted campaigns
        - **🚀 Viral Content**: High-performing social media strategies
        """)
    
    with col2:
        st.subheader("🚀 Quick Start")
        st.markdown("""
        1. **Set up your API key** in the environment variables
        2. **Choose your preferred Claude model** for each task
        3. **Select advanced features** from the sidebar
        4. **Generate premium content** with Claude's latest capabilities
        5. **Download or export** your results
        """)
        
        if st.button("Test Claude Connection"):
            if st.session_state.claude_client:
                try:
                    model = get_model_selector()
                    response = st.session_state.claude_client.generate_content(
                        "Say 'Hello from Claude!' in a friendly way.",
                        model=model
                    )
                    st.success("✅ Claude connection successful!")
                    st.info(response)
                except Exception as e:
                    st.error(f"❌ Connection failed: {e}")

def show_content_generation():
    """Content generation page"""
    st.header("📝 Advanced Content Generation")
    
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
            ["professional", "casual", "friendly", "authoritative", "conversational", "luxury", "urgent"]
        )
    
    with col2:
        st.subheader("Advanced Options")
        model = get_model_selector()
        
        content_type = st.selectbox(
            "What type of content do you need?",
            ["Marketing Copy", "Social Media Post", "Blog Post", "Ad Copy", "Product Description", "Brand Story"]
        )
        
        if st.button("Generate Advanced Content"):
            if product_description and target_audience:
                with st.spinner("Generating advanced content with Claude..."):
                    try:
                        copy = st.session_state.claude_client.generate_marketing_copy(
                            product_description=product_description,
                            target_audience=target_audience,
                            tone=tone,
                            model=model
                        )
                        
                        st.success("Advanced content generated successfully!")
                        
                        # Display results
                        st.subheader("Generated Content")
                        st.json(copy)
                        
                        # Download button
                        st.download_button(
                            label="Download JSON",
                            data=json.dumps(copy, indent=2),
                            file_name=f"advanced_marketing_copy_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
                        
                    except Exception as e:
                        st.error(f"Error generating content: {e}")
            else:
                st.warning("Please fill in all required fields.")

def show_campaign_creation():
    """Campaign creation page"""
    st.header("📢 Advanced Social Media Campaign Creation")
    
    col1, col2 = st.columns(2)
    
    with col1:
        campaign_name = st.text_input("Campaign Name")
        platform = st.selectbox(
            "Platform",
            ["twitter", "facebook", "instagram", "linkedin", "tiktok", "youtube"]
        )
        
        product_description = st.text_area("Product/Service Description")
        target_audience = st.text_area("Target Audience")
    
    with col2:
        st.subheader("Advanced Options")
        model = get_model_selector()
        
        if st.button("Create Advanced Campaign"):
            if campaign_name and product_description and target_audience:
                with st.spinner("Creating advanced campaign with Claude..."):
                    try:
                        campaign = st.session_state.marketing_automation.create_social_media_campaign(
                            campaign_name=campaign_name,
                            platform=platform,
                            product_info={"description": product_description},
                            target_audience=target_audience,
                            model=model
                        )
                        
                        st.success("Advanced campaign created successfully!")
                        st.json(campaign)
                        
                        # Download button
                        st.download_button(
                            label="Download Campaign",
                            data=json.dumps(campaign, indent=2),
                            file_name=f"advanced_campaign_{campaign_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
                        
                    except Exception as e:
                        st.error(f"Error creating campaign: {e}")
            else:
                st.warning("Please fill in all required fields.")

def show_email_sequences():
    """Email sequences page"""
    st.header("📧 Advanced Email Sequence Generation")
    
    col1, col2 = st.columns(2)
    
    with col1:
        sequence_name = st.text_input("Sequence Name")
        product_description = st.text_area("Product/Service Description")
        target_audience = st.text_area("Target Audience")
        num_emails = st.slider("Number of Emails", 3, 15, 5)
    
    with col2:
        st.subheader("Advanced Options")
        model = get_model_selector()
        
        if st.button("Generate Advanced Email Sequence"):
            if sequence_name and product_description and target_audience:
                with st.spinner("Generating advanced email sequence..."):
                    try:
                        emails = st.session_state.marketing_automation.generate_email_sequence(
                            sequence_name=sequence_name,
                            product_info={"description": product_description},
                            target_audience=target_audience,
                            num_emails=num_emails,
                            model=model
                        )
                        
                        st.success("Advanced email sequence generated successfully!")
                        
                        # Display emails
                        for i, email in enumerate(emails, 1):
                            with st.expander(f"Email {i}: {email.get('subject', 'No subject')}"):
                                st.write(f"**Subject:** {email.get('subject', 'N/A')}")
                                st.write(f"**Preview:** {email.get('preview_text', 'N/A')}")
                                st.write(f"**Body:** {email.get('body', 'N/A')}")
                                st.write(f"**CTA:** {email.get('cta', 'N/A')}")
                                st.write(f"**Behavioral Triggers:** {email.get('behavioral_triggers', 'N/A')}")
                                st.write(f"**Personalization:** {email.get('personalization_hooks', 'N/A')}")
                        
                        # Download button
                        st.download_button(
                            label="Download Email Sequence",
                            data=json.dumps(emails, indent=2),
                            file_name=f"advanced_email_sequence_{sequence_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
                        
                    except Exception as e:
                        st.error(f"Error generating email sequence: {e}")
            else:
                st.warning("Please fill in all required fields.")

def show_landing_pages():
    """Landing pages page"""
    st.header("🏠 Advanced Landing Page Copy")
    
    col1, col2 = st.columns(2)
    
    with col1:
        page_name = st.text_input("Landing Page Name")
        product_description = st.text_area("Product/Service Description")
        target_audience = st.text_area("Target Audience")
        conversion_goal = st.text_input("Conversion Goal", placeholder="e.g., Sign up, Purchase, Download")
    
    with col2:
        st.subheader("Advanced Options")
        model = get_model_selector()
        
        if st.button("Generate Advanced Landing Page Copy"):
            if page_name and product_description and target_audience and conversion_goal:
                with st.spinner("Generating advanced landing page copy..."):
                    try:
                        landing_page = st.session_state.marketing_automation.create_landing_page_copy(
                            page_name=page_name,
                            product_info={"description": product_description},
                            target_audience=target_audience,
                            conversion_goal=conversion_goal,
                            model=model
                        )
                        
                        st.success("Advanced landing page copy generated successfully!")
                        st.json(landing_page)
                        
                        # Download button
                        st.download_button(
                            label="Download Landing Page Copy",
                            data=json.dumps(landing_page, indent=2),
                            file_name=f"advanced_landing_page_{page_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
                        
                    except Exception as e:
                        st.error(f"Error generating landing page copy: {e}")
            else:
                st.warning("Please fill in all required fields.")

def show_competitor_analysis():
    """Competitor analysis page"""
    st.header("🔍 Advanced Competitor Analysis")
    
    competitor_urls = st.text_area(
        "Competitor URLs (one per line)",
        placeholder="https://competitor1.com\nhttps://competitor2.com"
    )
    
    analysis_focus = st.selectbox(
        "Analysis Focus",
        ["content strategy", "messaging", "value propositions", "target audience", "content gaps", 
         "pricing strategy", "technology stack", "customer experience", "market positioning"]
    )
    
    model = get_model_selector()
    
    if st.button("Perform Advanced Analysis"):
        if competitor_urls:
            urls = [url.strip() for url in competitor_urls.split('\n') if url.strip()]
            
            with st.spinner("Performing advanced competitor analysis..."):
                try:
                    analysis = st.session_state.marketing_automation.analyze_competitor_content(
                        competitor_urls=urls,
                        analysis_focus=analysis_focus,
                        model=model
                    )
                    
                    st.success("Advanced competitor analysis completed!")
                    st.json(analysis)
                    
                    # Download button
                    st.download_button(
                        label="Download Analysis",
                        data=json.dumps(analysis, indent=2),
                        file_name=f"advanced_competitor_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )
                    
                except Exception as e:
                    st.error(f"Error analyzing competitors: {e}")
        else:
            st.warning("Please enter competitor URLs.")

def show_content_calendar():
    """Content calendar page"""
    st.header("📅 Advanced Content Calendar")
    
    col1, col2 = st.columns(2)
    
    with col1:
        content_themes = st.text_area(
            "Content Themes (one per line)",
            placeholder="AI in Marketing\nDigital Transformation\nCustomer Experience"
        )
        
        duration_weeks = st.slider("Duration (weeks)", 1, 16, 4)
        
        platforms = st.multiselect(
            "Platforms",
            ["twitter", "facebook", "instagram", "linkedin", "tiktok", "youtube", "blog"],
            default=["twitter", "linkedin", "blog"]
        )
    
    with col2:
        st.subheader("Advanced Options")
        model = get_model_selector()
        
        if st.button("Generate Advanced Content Calendar"):
            if content_themes and platforms:
                themes = [theme.strip() for theme in content_themes.split('\n') if theme.strip()]
                
                with st.spinner("Generating advanced content calendar..."):
                    try:
                        calendar = st.session_state.marketing_automation.generate_content_calendar(
                            content_themes=themes,
                            duration_weeks=duration_weeks,
                            platforms=platforms,
                            model=model
                        )
                        
                        st.success("Advanced content calendar generated successfully!")
                        st.json(calendar)
                        
                        # Download button
                        st.download_button(
                            label="Download Content Calendar",
                            data=json.dumps(calendar, indent=2),
                            file_name=f"advanced_content_calendar_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
                        
                    except Exception as e:
                        st.error(f"Error generating content calendar: {e}")
            else:
                st.warning("Please fill in all required fields.")

def show_brand_strategy():
    """Brand strategy page"""
    st.header("🎨 Advanced Brand Strategy")
    
    col1, col2 = st.columns(2)
    
    with col1:
        company_name = st.text_input("Company Name")
        company_description = st.text_area("Company Description")
        company_values = st.text_area("Company Values (one per line)")
        target_market = st.text_area("Target Market")
    
    with col2:
        competitors = st.text_area("Competitors (one per line)")
        model = get_model_selector()
        
        if st.button("Create Advanced Brand Strategy"):
            if company_name and company_description and target_market:
                with st.spinner("Creating advanced brand strategy..."):
                    try:
                        company_info = {
                            "name": company_name,
                            "description": company_description,
                            "values": [value.strip() for value in company_values.split('\n') if value.strip()]
                        }
                        
                        competitor_list = [comp.strip() for comp in competitors.split('\n') if comp.strip()]
                        
                        strategy = st.session_state.claude_client.create_brand_strategy(
                            company_info=company_info,
                            target_market=target_market,
                            competitors=competitor_list,
                            model=model
                        )
                        
                        st.success("Advanced brand strategy created successfully!")
                        st.json(strategy)
                        
                        # Download button
                        st.download_button(
                            label="Download Brand Strategy",
                            data=json.dumps(strategy, indent=2),
                            file_name=f"advanced_brand_strategy_{company_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
                        
                    except Exception as e:
                        st.error(f"Error creating brand strategy: {e}")
            else:
                st.warning("Please fill in all required fields.")

def show_seo_content():
    """SEO content page"""
    st.header("🔍 Advanced SEO Content Generation")
    
    col1, col2 = st.columns(2)
    
    with col1:
        topic = st.text_input("Main Topic")
        target_keywords = st.text_area("Target Keywords (comma-separated)")
        content_type = st.selectbox(
            "Content Type",
            ["blog_post", "landing_page", "product_description", "service_page", "about_page"]
        )
        word_count = st.slider("Word Count", 500, 3000, 1500)
    
    with col2:
        st.subheader("Advanced Options")
        model = get_model_selector()
        
        if st.button("Generate Advanced SEO Content"):
            if topic and target_keywords:
                with st.spinner("Generating advanced SEO content..."):
                    try:
                        keywords = [kw.strip() for kw in target_keywords.split(',')]
                        
                        seo_content = st.session_state.claude_client.generate_seo_content(
                            topic=topic,
                            target_keywords=keywords,
                            content_type=content_type,
                            word_count=word_count,
                            model=model
                        )
                        
                        st.success("Advanced SEO content generated successfully!")
                        st.json(seo_content)
                        
                        # Download button
                        st.download_button(
                            label="Download SEO Content",
                            data=json.dumps(seo_content, indent=2),
                            file_name=f"advanced_seo_content_{topic.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
                        
                    except Exception as e:
                        st.error(f"Error generating SEO content: {e}")
            else:
                st.warning("Please fill in all required fields.")

def show_marketing_automation():
    """Marketing automation page"""
    st.header("⚡ Advanced Marketing Automation Workflow")
    
    col1, col2 = st.columns(2)
    
    with col1:
        business_type = st.text_input("Business Type")
        target_audience = st.text_area("Target Audience")
        goals = st.text_area("Marketing Goals (one per line)")
    
    with col2:
        st.subheader("Advanced Options")
        model = get_model_selector()
        
        if st.button("Create Advanced Marketing Automation Workflow"):
            if business_type and target_audience and goals:
                with st.spinner("Creating advanced marketing automation workflow..."):
                    try:
                        goal_list = [goal.strip() for goal in goals.split('\n') if goal.strip()]
                        
                        workflow = st.session_state.marketing_automation.create_marketing_automation_workflow(
                            business_type=business_type,
                            target_audience=target_audience,
                            goals=goal_list,
                            model=model
                        )
                        
                        st.success("Advanced marketing automation workflow created successfully!")
                        st.json(workflow)
                        
                        # Download button
                        st.download_button(
                            label="Download Workflow",
                            data=json.dumps(workflow, indent=2),
                            file_name=f"advanced_marketing_automation_{business_type.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
                        
                    except Exception as e:
                        st.error(f"Error creating marketing automation workflow: {e}")
            else:
                st.warning("Please fill in all required fields.")

if __name__ == "__main__":
    main()
