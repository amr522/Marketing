#!/usr/bin/env python3
"""
41 BISTRO SAMPLE MARKETING GENERATOR
Creates sample marketing materials from your food photos
Using AI vision models to analyze and generate content
"""

import os
import json
import base64
import requests
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from pathlib import Path
from datetime import datetime
import random

print("""
╔══════════════════════════════════════════════════════╗
║   41 BISTRO AI MARKETING SAMPLE GENERATOR           ║
║   Creating Beautiful Marketing Materials            ║
╚══════════════════════════════════════════════════════╝
""")

class MarketingSampleGenerator:
    def __init__(self):
        self.pics_dir = Path("/Users/amroheidak/Marketing/Data/Pics")
        self.output_dir = Path("marketing_samples")
        self.output_dir.mkdir(exist_ok=True)
        
        # Use the fastest vision model
        self.vision_model = "bakllava:latest"
        self.ollama_url = "http://localhost:11434/api/generate"
        
        # Sample marketing campaigns
        self.campaigns = [
            {
                "name": "Tuesday Lunch Special",
                "headline": "TRUFFLE TUESDAY",
                "price": "$15",
                "description": "45-minute express lunch",
                "cta": "Order Now",
                "color_scheme": "warm"
            },
            {
                "name": "Wine Wednesday",
                "headline": "WINE & DINE",
                "price": "25% Off Bottles",
                "description": "Perfect pairings all evening",
                "cta": "Reserve Table",
                "color_scheme": "elegant"
            },
            {
                "name": "Weekend Special",
                "headline": "WEEKEND FEAST",
                "price": "Chef's Selection",
                "description": "Live music Friday nights",
                "cta": "Book Now",
                "color_scheme": "vibrant"
            },
            {
                "name": "Family Sunday",
                "headline": "FAMILY SUNDAY",
                "price": "Kids Eat Free",
                "description": "Sunday family tradition",
                "cta": "Reserve",
                "color_scheme": "friendly"
            }
        ]
        
        # Color schemes
        self.color_schemes = {
            "warm": {
                "primary": "#8B0000",
                "secondary": "#FFD700",
                "text": "#FFFFFF"
            },
            "elegant": {
                "primary": "#2C1810",
                "secondary": "#D4AF37",
                "text": "#F5F5DC"
            },
            "vibrant": {
                "primary": "#DC143C",
                "secondary": "#FF6347",
                "text": "#FFFFFF"
            },
            "friendly": {
                "primary": "#FF6B6B",
                "secondary": "#4ECDC4",
                "text": "#FFFFFF"
            }
        }
    
    def analyze_image_with_ai(self, image_path):
        """Use AI to understand the food image"""
        print(f"\n🤖 AI analyzing: {image_path.name}")
        
        # Encode image
        with open(image_path, "rb") as img_file:
            base64_image = base64.b64encode(img_file.read()).decode('utf-8')
        
        prompt = """You are looking at a food photo from 41 Bistro, an upscale Italian restaurant.
        Analyze this image and identify:
        1. What type of dish this is (pasta, meat, seafood, appetizer, dessert, etc.)
        2. Key visual elements (colors, presentation, garnishes)
        3. Best marketing angle (romantic, family-friendly, quick lunch, gourmet)
        4. Suggested price point based on appearance
        
        Respond in JSON format with keys: dish_type, visual_elements, marketing_angle, suggested_price"""
        
        try:
            response = requests.post(
                self.ollama_url,
                json={
                    "model": self.vision_model,
                    "prompt": prompt,
                    "images": [base64_image],
                    "stream": False,
                    "options": {"temperature": 0.3, "num_predict": 200}
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                analysis_text = result.get('response', '')
                
                # Try to parse JSON from response
                try:
                    if '{' in analysis_text:
                        json_str = analysis_text[analysis_text.find('{'):analysis_text.rfind('}')+1]
                        analysis = json.loads(json_str)
                        print(f"   ✅ Identified: {analysis.get('dish_type', 'Italian specialty')}")
                        print(f"   💰 Suggested price: {analysis.get('suggested_price', '$20-30')}")
                        return analysis
                except:
                    pass
                
                # Fallback analysis
                print(f"   ✅ Analyzed as Italian specialty")
                return {
                    "dish_type": "Italian specialty",
                    "visual_elements": ["elegant presentation"],
                    "marketing_angle": "authentic Italian",
                    "suggested_price": "$18-25"
                }
                
        except Exception as e:
            print(f"   ⚠️ AI analysis failed, using smart defaults: {e}")
            
        # Smart fallback based on filename
        filename = image_path.stem.lower()
        if any(word in filename for word in ['pasta', 'spaghetti', 'penne', 'linguine']):
            return {"dish_type": "pasta", "marketing_angle": "comfort food", "suggested_price": "$16-22"}
        elif any(word in filename for word in ['pizza', 'margherita']):
            return {"dish_type": "pizza", "marketing_angle": "artisan", "suggested_price": "$14-20"}
        elif any(word in filename for word in ['wine', 'bottle', 'glass']):
            return {"dish_type": "beverage", "marketing_angle": "wine pairing", "suggested_price": "$12-15/glass"}
        else:
            return {"dish_type": "specialty", "marketing_angle": "chef's selection", "suggested_price": "$20-30"}
    
    def create_marketing_overlay(self, image_path, campaign, analysis):
        """Create professional marketing overlay on image"""
        print(f"   🎨 Creating {campaign['name']} version...")
        
        # Open and prepare image
        img = Image.open(image_path)
        
        # Resize for optimal display
        if img.width > 1200:
            ratio = 1200 / img.width
            new_size = (1200, int(img.height * ratio))
            img = img.resize(new_size, Image.Resampling.LANCZOS)
        
        # Get color scheme
        colors = self.color_schemes[campaign['color_scheme']]
        
        # Enhance image
        enhancer = ImageEnhance.Color(img)
        img = enhancer.enhance(1.2)  # Boost colors slightly
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(1.1)  # Increase contrast
        
        # Create overlay
        overlay = Image.new('RGBA', img.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        
        # Add gradient overlay at bottom
        gradient_height = 300
        for i in range(gradient_height):
            alpha = int(255 * (i / gradient_height) * 0.85)
            # Use primary color from scheme
            r, g, b = tuple(int(colors['primary'].lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
            draw.rectangle(
                [(0, img.height - gradient_height + i), 
                 (img.width, img.height - gradient_height + i + 1)],
                fill=(r, g, b, alpha)
            )
        
        # Add top banner
        banner_height = 120
        draw.rectangle(
            [(0, 0), (img.width, banner_height)],
            fill=(139, 0, 0, 220)  # Semi-transparent dark red
        )
        
        # Composite overlay
        img = Image.alpha_composite(img.convert('RGBA'), overlay)
        draw = ImageDraw.Draw(img)
        
        # Try to use nice fonts
        try:
            font_huge = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 72)
            font_large = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 56)
            font_medium = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 36)
            font_small = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 28)
        except:
            # Fallback fonts
            font_huge = ImageFont.load_default()
            font_large = ImageFont.load_default()
            font_medium = ImageFont.load_default()
            font_small = ImageFont.load_default()
        
        # Add restaurant name
        draw.text(
            (60, 35),
            "41 BISTRO",
            fill=(255, 255, 255),
            font=font_large,
            stroke_width=2,
            stroke_fill=(0, 0, 0)
        )
        
        # Add tagline
        draw.text(
            (img.width - 400, 50),
            "Authentic Italian",
            fill=(255, 215, 0),
            font=font_small
        )
        
        # Add campaign headline
        headline_y = img.height - 250
        draw.text(
            (60, headline_y),
            campaign['headline'],
            fill=(255, 255, 255),
            font=font_huge
        )
        
        # Add description
        draw.text(
            (60, headline_y + 90),
            campaign['description'],
            fill=(220, 220, 220),
            font=font_medium
        )
        
        # Add price badge
        badge_text = campaign['price']
        badge_x = img.width - 300
        badge_y = headline_y + 20
        
        # Draw price background
        draw.ellipse(
            [(badge_x - 20, badge_y - 20), 
             (badge_x + 250, badge_y + 80)],
            fill=(255, 215, 0, 230)
        )
        
        # Draw price text
        draw.text(
            (badge_x + 30, badge_y + 10),
            badge_text,
            fill=(139, 0, 0),
            font=font_large
        )
        
        # Add CTA button
        button_width = 280
        button_height = 70
        button_x = (img.width - button_width) // 2
        button_y = img.height - 90
        
        # Draw rounded button
        draw.rounded_rectangle(
            [(button_x, button_y), 
             (button_x + button_width, button_y + button_height)],
            radius=35,
            fill=(220, 20, 60)
        )
        
        # Add button text
        text_bbox = draw.textbbox((0, 0), campaign['cta'].upper(), font=font_medium)
        text_width = text_bbox[2] - text_bbox[0]
        text_x = button_x + (button_width - text_width) // 2
        
        draw.text(
            (text_x, button_y + 18),
            campaign['cta'].upper(),
            fill=(255, 255, 255),
            font=font_medium
        )
        
        # Add AI-detected dish info
        if analysis:
            dish_text = f"Featured: {analysis.get('dish_type', 'Chef Special').title()}"
            draw.text(
                (60, img.height - 40),
                dish_text,
                fill=(255, 255, 200),
                font=font_small
            )
        
        return img
    
    def create_social_media_versions(self, img, campaign_name):
        """Create different social media formats"""
        versions = {}
        
        # Instagram Square (1080x1080)
        print(f"   📱 Creating Instagram version...")
        instagram = self.make_square(img, 1080)
        versions['instagram'] = instagram
        
        # Facebook (1200x630)
        print(f"   📘 Creating Facebook version...")
        facebook = self.make_facebook_size(img)
        versions['facebook'] = facebook
        
        # Story (1080x1920)
        print(f"   📲 Creating Story version...")
        story = self.make_story_size(img, campaign_name)
        versions['story'] = story
        
        return versions
    
    def make_square(self, img, size):
        """Create square crop for Instagram"""
        # Calculate center crop
        min_dim = min(img.width, img.height)
        left = (img.width - min_dim) // 2
        top = (img.height - min_dim) // 2
        right = left + min_dim
        bottom = top + min_dim
        
        square = img.crop((left, top, right, bottom))
        return square.resize((size, size), Image.Resampling.LANCZOS)
    
    def make_facebook_size(self, img):
        """Create Facebook optimal size"""
        target_ratio = 1200 / 630
        current_ratio = img.width / img.height
        
        if current_ratio > target_ratio:
            # Image is wider
            new_width = int(img.height * target_ratio)
            left = (img.width - new_width) // 2
            img = img.crop((left, 0, left + new_width, img.height))
        else:
            # Image is taller
            new_height = int(img.width / target_ratio)
            top = (img.height - new_height) // 2
            img = img.crop((0, top, img.width, top + new_height))
        
        return img.resize((1200, 630), Image.Resampling.LANCZOS)
    
    def make_story_size(self, img, campaign_name):
        """Create vertical story format"""
        story = Image.new('RGBA', (1080, 1920), (0, 0, 0))
        
        # Resize image to fit
        img_ratio = 1080 / img.width
        new_height = int(img.height * img_ratio)
        img = img.resize((1080, new_height), Image.Resampling.LANCZOS)
        
        # Center vertically
        y_offset = (1920 - new_height) // 2
        story.paste(img, (0, y_offset))
        
        # Add campaign text overlay
        draw = ImageDraw.Draw(story)
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 64)
        except:
            font = ImageFont.load_default()
        
        draw.text(
            (540, 1750),
            campaign_name.upper(),
            fill=(255, 255, 255),
            font=font,
            anchor="mm",
            stroke_width=3,
            stroke_fill=(139, 0, 0)
        )
        
        return story
    
    def generate_samples(self, num_samples=5):
        """Generate sample marketing materials"""
        
        # Get image files
        image_files = list(self.pics_dir.glob("*.JPG")) + list(self.pics_dir.glob("*.jpg"))
        
        if not image_files:
            print("❌ No JPG images found in Data/Pics directory")
            return
        
        print(f"\n✅ Found {len(image_files)} images to process")
        
        # Process selected images
        samples_to_create = min(num_samples, len(image_files))
        selected_images = random.sample(image_files, samples_to_create)
        
        results = []
        
        for idx, image_path in enumerate(selected_images, 1):
            print(f"\n{'='*60}")
            print(f"Processing Image {idx}/{samples_to_create}: {image_path.name}")
            print('='*60)
            
            # Analyze with AI
            analysis = self.analyze_image_with_ai(image_path)
            
            # Create marketing version for each campaign
            campaign = self.campaigns[idx % len(self.campaigns)]
            
            print(f"\n📊 Creating '{campaign['name']}' campaign...")
            
            # Create main marketing image
            marketing_img = self.create_marketing_overlay(image_path, campaign, analysis)
            
            # Save main version
            output_name = f"sample_{idx}_{campaign['name'].replace(' ', '_').lower()}.png"
            output_path = self.output_dir / output_name
            marketing_img.save(output_path, 'PNG', quality=95)
            print(f"   ✅ Saved: {output_path}")
            
            # Create social media versions
            social_versions = self.create_social_media_versions(marketing_img, campaign['name'])
            
            # Save social versions
            for platform, img in social_versions.items():
                social_name = f"sample_{idx}_{platform}.png"
                social_path = self.output_dir / social_name
                img.save(social_path, 'PNG', quality=95)
                print(f"   ✅ {platform.title()}: {social_path}")
            
            results.append({
                "original": str(image_path),
                "campaign": campaign['name'],
                "analysis": analysis,
                "outputs": {
                    "main": str(output_path),
                    "instagram": str(self.output_dir / f"sample_{idx}_instagram.png"),
                    "facebook": str(self.output_dir / f"sample_{idx}_facebook.png"),
                    "story": str(self.output_dir / f"sample_{idx}_story.png")
                }
            })
        
        # Save results summary
        with open(self.output_dir / 'samples_summary.json', 'w') as f:
            json.dump(results, f, indent=2)
        
        return results

def main():
    """Generate marketing samples"""
    
    generator = MarketingSampleGenerator()
    
    print("\n🚀 Starting sample generation...")
    print("   Using BakLLaVA vision model for AI analysis")
    print("   Creating multiple campaign variations")
    
    # Generate samples
    results = generator.generate_samples(num_samples=5)
    
    if results:
        print(f"""
╔══════════════════════════════════════════════════════╗
║   ✅ SAMPLE GENERATION COMPLETE!                    ║
╚══════════════════════════════════════════════════════╝

📊 CREATED {len(results)} SAMPLE CAMPAIGNS:

📁 OUTPUT LOCATION: marketing_samples/

FILES CREATED:
""")
        for i, result in enumerate(results, 1):
            print(f"\n{i}. {result['campaign']}:")
            print(f"   • Main: sample_{i}_*.png")
            print(f"   • Instagram: sample_{i}_instagram.png")
            print(f"   • Facebook: sample_{i}_facebook.png")
            print(f"   • Story: sample_{i}_story.png")
        
        print(f"""
📸 FEATURES DEMONSTRATED:
• AI food image analysis
• Dynamic content generation
• Professional overlays
• Multi-platform optimization
• Brand consistency

🎯 NEXT STEPS:
1. Review samples in 'marketing_samples' folder
2. Select best performing designs
3. Run batch processing on all images
4. Schedule email campaigns

Ready to process all {len(list(generator.pics_dir.glob('*.JPG')))} images!
""")
    else:
        print("\n❌ No samples generated. Check image directory.")

if __name__ == "__main__":
    main()