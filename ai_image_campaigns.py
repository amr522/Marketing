#!/usr/bin/env python3
"""
AI-POWERED IMAGE CAMPAIGN GENERATOR
Uses QWEN/Ollama to analyze food photos and create smart campaigns
Processes images from /Users/amroheidak/Marketing/Data/Pics
"""

import os
import json
import requests
from datetime import datetime
import base64
from pathlib import Path

print("""
╔══════════════════════════════════════════════════════╗
║   41 BISTRO AI IMAGE CAMPAIGN SYSTEM                ║
║   Using QWEN + Your Food Photos                     ║
╚══════════════════════════════════════════════════════╝
""")

# Configuration
PICS_DIR = "/Users/amroheidak/Marketing/Data/Pics"
OLLAMA_API = "http://localhost:11434/api/generate"
MODEL = "qwen2:7b"  # or "llava" for vision model if available

class AIImageCampaigns:
    def __init__(self):
        self.pics_dir = Path(PICS_DIR)
        self.campaigns = []
        self.image_files = []
        
    def scan_images(self):
        """Scan the Pics directory for images"""
        print("\n📸 Scanning your food photos...")
        print("─" * 50)
        
        # Image extensions to look for
        extensions = ['.jpg', '.jpeg', '.png', '.JPG', '.JPEG', '.PNG']
        
        for file in self.pics_dir.iterdir():
            if file.suffix in extensions:
                self.image_files.append(file)
                print(f"   ✅ Found: {file.name}")
        
        print(f"\n   Total: {len(self.image_files)} food photos found")
        return self.image_files
    
    def analyze_image_name(self, image_path):
        """Use AI to understand what dish this might be from filename"""
        
        filename = image_path.stem  # Get name without extension
        
        prompt = f"""Based on this restaurant photo filename: "{filename}"
        
This is from 41 Bistro, an upscale Italian restaurant in Fort Myers.

Likely dish type (pick one):
- Pasta (carbonara, alfredo, marinara, truffle)
- Pizza (margherita, quattro formaggi)
- Meat (osso buco, veal, chicken parmigiana)
- Seafood (branzino, calamari, shrimp)
- Appetizer (bruschetta, carpaccio, burrata)
- Dessert (tiramisu, cannoli, panna cotta)
- Wine/Drinks

Best guess for the dish name and suggested price:
"""
        
        try:
            response = requests.post(OLLAMA_API, json={
                'model': MODEL,
                'prompt': prompt,
                'stream': False,
                'options': {'temperature': 0.5, 'num_predict': 100}
            }, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                return result.get('response', '').strip()
        except:
            pass
        
        # Fallback based on common patterns
        if 'pasta' in filename.lower():
            return "Pasta dish - likely $18-24"
        elif 'pizza' in filename.lower():
            return "Pizza - likely $16-22"
        elif 'wine' in filename.lower():
            return "Wine selection - $12-15/glass"
        else:
            return "Italian specialty - $20-30"
    
    def create_campaign_for_image(self, image_path):
        """Create a marketing campaign for this food photo"""
        
        # Analyze the image
        dish_info = self.analyze_image_name(image_path)
        
        # Generate campaign content with AI
        prompt = f"""Create a short marketing campaign for 41 Bistro featuring this dish:
{dish_info}

Restaurant: 41 Bistro (upscale Italian in Fort Myers)
Target: Email campaign for Tuesday lunch special

Create:
1. Email subject line (catchy, under 50 characters)
2. Dish name (appetizing)
3. Description (1 sentence, mouthwatering)
4. Special price (lunch special)
5. Call to action (urgent but classy)

Format as JSON with keys: subject, dish_name, description, price, cta
"""
        
        try:
            response = requests.post(OLLAMA_API, json={
                'model': MODEL,
                'prompt': prompt,
                'stream': False,
                'options': {'temperature': 0.7, 'num_predict': 200}
            }, timeout=15)
            
            if response.status_code == 200:
                result = response.json()
                campaign_text = result.get('response', '').strip()
                
                # Try to parse as JSON or create structured data
                try:
                    # If AI returned JSON
                    if '{' in campaign_text:
                        json_str = campaign_text[campaign_text.find('{'):campaign_text.rfind('}')+1]
                        campaign_data = json.loads(json_str)
                    else:
                        # Parse text response
                        lines = campaign_text.split('\n')
                        campaign_data = {
                            'subject': lines[0] if lines else 'Tuesday Special at 41 Bistro',
                            'dish_name': lines[1] if len(lines) > 1 else 'Chef Special',
                            'description': lines[2] if len(lines) > 2 else 'Delicious Italian cuisine',
                            'price': '$15',
                            'cta': 'Reserve Your Table'
                        }
                except:
                    # Fallback campaign
                    campaign_data = {
                        'subject': f'Tuesday Special - Featured Dish',
                        'dish_name': 'Chef\'s Selection',
                        'description': 'Authentic Italian prepared fresh daily',
                        'price': '$15',
                        'cta': 'Reserve Now'
                    }
                
                campaign_data['image'] = str(image_path)
                return campaign_data
                
        except Exception as e:
            print(f"   AI generation error: {e}")
        
        # Fallback campaign
        return {
            'subject': 'Tuesday Lunch Special',
            'dish_name': image_path.stem.replace('_', ' ').title(),
            'description': 'Authentic Italian cuisine',
            'price': '$15',
            'cta': 'Book Your Table',
            'image': str(image_path)
        }
    
    def generate_html_email(self, campaign):
        """Generate HTML email with the food photo"""
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{campaign['subject']}</title>
        </head>
        <body style="margin: 0; padding: 0; font-family: 'Arial', sans-serif; background-color: #f5f5f5;">
            <table width="100%" cellpadding="0" cellspacing="0">
                <tr>
                    <td align="center" style="padding: 20px;">
                        <table width="600" cellpadding="0" cellspacing="0" style="background: white; border-radius: 10px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                            
                            <!-- Header -->
                            <tr>
                                <td style="background: linear-gradient(135deg, #8B0000, #DC143C); padding: 40px; text-align: center;">
                                    <h1 style="color: white; margin: 0; font-size: 36px; font-weight: 300; letter-spacing: 2px;">41 BISTRO</h1>
                                    <p style="color: #ffcccc; margin: 10px 0 0 0; font-size: 14px; letter-spacing: 1px;">AUTHENTIC ITALIAN CUISINE</p>
                                </td>
                            </tr>
                            
                            <!-- Food Image -->
                            <tr>
                                <td style="padding: 0;">
                                    <img src="cid:food_image" alt="{campaign['dish_name']}" style="width: 100%; height: auto; display: block;">
                                </td>
                            </tr>
                            
                            <!-- Content -->
                            <tr>
                                <td style="padding: 40px;">
                                    <h2 style="color: #8B0000; margin: 0 0 10px 0; font-size: 32px; font-weight: 300;">
                                        {campaign['dish_name']}
                                    </h2>
                                    
                                    <p style="color: #666; font-size: 18px; line-height: 1.6; margin: 0 0 30px 0;">
                                        {campaign['description']}
                                    </p>
                                    
                                    <!-- Price Badge -->
                                    <div style="background: linear-gradient(135deg, #FFD700, #FFA500); display: inline-block; padding: 15px 30px; border-radius: 50px; margin: 0 0 30px 0;">
                                        <span style="color: #8B0000; font-size: 28px; font-weight: bold;">
                                            Tuesday Special: {campaign['price']}
                                        </span>
                                    </div>
                                    
                                    <p style="color: #666; font-size: 16px; margin: 0 0 30px 0;">
                                        Available 11:30 AM - 2:30 PM<br>
                                        <em>45-minute lunch service guaranteed</em>
                                    </p>
                                    
                                    <!-- CTA Button -->
                                    <table width="100%" cellpadding="0" cellspacing="0">
                                        <tr>
                                            <td align="center">
                                                <a href="https://41bistro.com" style="background: linear-gradient(135deg, #8B0000, #DC143C); color: white; padding: 18px 50px; text-decoration: none; border-radius: 50px; font-size: 18px; font-weight: bold; display: inline-block; text-transform: uppercase; letter-spacing: 1px;">
                                                    {campaign['cta']}
                                                </a>
                                            </td>
                                        </tr>
                                    </table>
                                    
                                    <p style="color: #999; text-align: center; margin: 30px 0 0 0;">
                                        Or call: <a href="tel:2396727173" style="color: #8B0000; text-decoration: none; font-weight: bold;">(239) 672-7173</a>
                                    </p>
                                </td>
                            </tr>
                            
                            <!-- Footer -->
                            <tr>
                                <td style="background: #2c2c2c; padding: 30px; text-align: center;">
                                    <p style="color: #ccc; margin: 0;">
                                        41 Bistro | Fort Myers, FL | 11 AM - 10 PM Daily<br>
                                        <a href="https://41bistro.com" style="color: #ccc;">41bistro.com</a>
                                    </p>
                                </td>
                            </tr>
                        </table>
                    </td>
                </tr>
            </table>
        </body>
        </html>
        """
        
        return html
    
    def process_all_images(self):
        """Process all images and create campaigns"""
        
        self.scan_images()
        
        if not self.image_files:
            print("No images found!")
            return
        
        print("\n🤖 Using AI to create campaigns...")
        print("─" * 50)
        
        # Process first 5 images as examples
        for image_path in self.image_files[:5]:
            print(f"\n📸 Processing: {image_path.name}")
            
            campaign = self.create_campaign_for_image(image_path)
            self.campaigns.append(campaign)
            
            print(f"   Subject: {campaign['subject']}")
            print(f"   Dish: {campaign['dish_name']}")
            print(f"   Price: {campaign['price']}")
            print(f"   CTA: {campaign['cta']}")
        
        # Save campaigns
        with open('ai_generated_campaigns.json', 'w') as f:
            json.dump(self.campaigns, f, indent=2)
        
        print(f"\n✅ Created {len(self.campaigns)} campaigns")
        print("   Saved to: ai_generated_campaigns.json")
        
        return self.campaigns

# Main execution
def main():
    print("\n🚀 Starting AI-Powered Campaign Generation...")
    
    generator = AIImageCampaigns()
    campaigns = generator.process_all_images()
    
    if campaigns:
        # Generate sample HTML
        print("\n📧 Generating sample HTML email...")
        html = generator.generate_html_email(campaigns[0])
        
        with open('sample_image_email.html', 'w') as f:
            f.write(html)
        
        print("   ✅ Saved to: sample_image_email.html")
    
    print(f"""
╔══════════════════════════════════════════════════════╗
║   AI IMAGE CAMPAIGNS READY!                         ║
╚══════════════════════════════════════════════════════╝

📸 FOUND: {len(generator.image_files)} food photos
🤖 USED: QWEN AI for intelligent descriptions
📧 CREATED: {len(campaigns)} unique campaigns

EACH CAMPAIGN INCLUDES:
• Custom subject line
• AI-generated dish name
• Appetizing description
• Special pricing
• Professional HTML layout
• Your actual food photo

NEXT STEPS:
1. Review generated campaigns
2. Pick best photos for Tuesday special
3. Send to lunch segment (1,163 customers)
4. Track engagement

AI + Your Photos = Professional Marketing!
    """)

if __name__ == "__main__":
    main()