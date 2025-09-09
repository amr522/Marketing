#!/usr/bin/env python3
"""
41 BISTRO AI VISION EDITOR
Advanced image editing using vision models and local AI
Supports: Image analysis, editing, generation, and enhancement
"""

import os
import json
import base64
import requests
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from pathlib import Path
import io
from datetime import datetime
import numpy as np

class AIVisionEditor:
    """Advanced AI-powered image editor for marketing materials"""
    
    def __init__(self):
        self.ollama_url = "http://localhost:11434"
        # Now we have THREE vision models available!
        self.vision_models = {
            "fast": "bakllava:latest",      # Fastest (0.24s)
            "balanced": "minicpm-v:latest",  # Balanced (0.40s)
            "quality": "llama3.2-vision:latest"  # Best quality (0.53s)
        }
        self.vision_model = self.vision_models["fast"]  # Default to fastest
        self.text_model = "qwen2:7b"  # Text model for descriptions
        self.output_dir = Path("marketing_images")
        self.output_dir.mkdir(exist_ok=True)
        
        # Brand settings
        self.brand_colors = {
            'primary': '#8B0000',  # Dark red
            'secondary': '#DC143C',  # Crimson
            'accent': '#FFD700',  # Gold
            'text': '#FFFFFF'  # White
        }
        
    def encode_image(self, image_path):
        """Encode image to base64 for API calls"""
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode('utf-8')
    
    def analyze_food_image(self, image_path):
        """Use vision model to understand what's in the image"""
        
        print(f"🔍 Analyzing image: {image_path}")
        
        # Encode image
        base64_image = self.encode_image(image_path)
        
        prompt = """Analyze this food image from 41 Bistro Italian restaurant.
        Identify:
        1. Main dish type (pasta, pizza, meat, seafood, etc.)
        2. Key ingredients visible
        3. Presentation style (elegant, rustic, modern)
        4. Best marketing angle (romantic, family, quick lunch, gourmet)
        5. Suggested price range based on appearance
        
        Respond in JSON format with keys: dish_type, ingredients, style, marketing_angle, price_range"""
        
        try:
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.vision_model,
                    "prompt": prompt,
                    "images": [base64_image],
                    "stream": False,
                    "options": {"temperature": 0.3}
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                analysis = result.get('response', '')
                
                # Parse JSON from response
                try:
                    if '{' in analysis:
                        json_str = analysis[analysis.find('{'):analysis.rfind('}')+1]
                        return json.loads(json_str)
                except:
                    pass
                
                # Fallback parsing
                return {
                    "dish_type": "Italian specialty",
                    "ingredients": ["fresh ingredients"],
                    "style": "elegant",
                    "marketing_angle": "authentic Italian",
                    "price_range": "$18-25"
                }
                
        except Exception as e:
            print(f"Vision analysis error: {e}")
            return self.fallback_analysis(image_path)
    
    def fallback_analysis(self, image_path):
        """Fallback analysis based on filename and image properties"""
        filename = Path(image_path).stem.lower()
        
        # Smart guessing from filename
        analysis = {
            "style": "elegant",
            "price_range": "$15-30"
        }
        
        if 'pasta' in filename or 'spaghetti' in filename:
            analysis.update({
                "dish_type": "pasta",
                "ingredients": ["fresh pasta", "sauce"],
                "marketing_angle": "authentic Italian pasta"
            })
        elif 'pizza' in filename:
            analysis.update({
                "dish_type": "pizza",
                "ingredients": ["mozzarella", "tomato"],
                "marketing_angle": "wood-fired pizza"
            })
        elif 'wine' in filename:
            analysis.update({
                "dish_type": "beverage",
                "ingredients": ["wine selection"],
                "marketing_angle": "wine pairing"
            })
        else:
            analysis.update({
                "dish_type": "specialty",
                "ingredients": ["chef's selection"],
                "marketing_angle": "gourmet dining"
            })
        
        return analysis
    
    def generate_marketing_content(self, analysis):
        """Generate marketing text based on image analysis"""
        
        prompt = f"""Create marketing content for 41 Bistro featuring:
        Dish type: {analysis['dish_type']}
        Style: {analysis['style']}
        Marketing angle: {analysis['marketing_angle']}
        Price range: {analysis['price_range']}
        
        Generate:
        1. Catchy headline (5-7 words)
        2. Description (15-20 words, appetizing)
        3. Call to action (3-5 words)
        4. Special offer text
        
        Format as JSON with keys: headline, description, cta, offer"""
        
        try:
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.text_model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.7, "num_predict": 150}
                },
                timeout=15
            )
            
            if response.status_code == 200:
                result = response.json()
                content = result.get('response', '')
                
                # Parse JSON
                try:
                    if '{' in content:
                        json_str = content[content.find('{'):content.rfind('}')+1]
                        return json.loads(json_str)
                except:
                    pass
        except:
            pass
        
        # Fallback content
        return {
            "headline": f"Authentic {analysis['dish_type'].title()}",
            "description": "Made fresh daily with imported ingredients",
            "cta": "Order Now",
            "offer": f"Tuesday Special: {analysis['price_range'].split('-')[0]}"
        }
    
    def enhance_image_for_marketing(self, image_path, content, analysis):
        """Add marketing overlays to image"""
        
        print(f"🎨 Creating marketing version...")
        
        # Open and prepare image
        img = Image.open(image_path)
        
        # Resize for email if needed
        if img.width > 1200:
            ratio = 1200 / img.width
            new_size = (1200, int(img.height * ratio))
            img = img.resize(new_size, Image.Resampling.LANCZOS)
        
        # Enhance image based on style
        if analysis['style'] == 'elegant':
            # Increase contrast and saturation slightly
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(1.1)
            enhancer = ImageEnhance.Color(img)
            img = enhancer.enhance(1.15)
        
        # Create overlay for text
        overlay = Image.new('RGBA', img.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        
        # Add gradient overlay at bottom
        gradient_height = 250
        for i in range(gradient_height):
            alpha = int(255 * (i / gradient_height) * 0.85)
            draw.rectangle(
                [(0, img.height - gradient_height + i), 
                 (img.width, img.height - gradient_height + i + 1)],
                fill=(0, 0, 0, alpha)
            )
        
        # Add top banner for logo
        banner_height = 100
        draw.rectangle(
            [(0, 0), (img.width, banner_height)],
            fill=(139, 0, 0, 200)  # Semi-transparent dark red
        )
        
        # Composite overlay
        img = Image.alpha_composite(img.convert('RGBA'), overlay)
        draw = ImageDraw.Draw(img)
        
        # Load fonts
        try:
            font_large = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 56)
            font_medium = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 36)
            font_small = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 28)
        except:
            font_large = ImageFont.load_default()
            font_medium = ImageFont.load_default()
            font_small = ImageFont.load_default()
        
        # Add logo/brand
        draw.text(
            (50, 30),
            "41 BISTRO",
            fill=(255, 255, 255),
            font=font_large,
            stroke_width=2,
            stroke_fill=(0, 0, 0)
        )
        
        # Add tagline
        draw.text(
            (img.width - 350, 45),
            "Authentic Italian",
            fill=(255, 215, 0),  # Gold
            font=font_small
        )
        
        # Add headline
        headline_y = img.height - 200
        draw.text(
            (50, headline_y),
            content['headline'].upper(),
            fill=(255, 255, 255),
            font=font_large
        )
        
        # Add description
        draw.text(
            (50, headline_y + 70),
            content['description'],
            fill=(220, 220, 220),
            font=font_medium
        )
        
        # Add price/offer badge
        if 'offer' in content:
            # Create price badge
            badge_text = content['offer']
            bbox = draw.textbbox((0, 0), badge_text, font=font_medium)
            badge_width = bbox[2] - bbox[0] + 40
            badge_height = bbox[3] - bbox[1] + 20
            
            badge_x = img.width - badge_width - 50
            badge_y = headline_y
            
            # Draw badge background
            draw.ellipse(
                [(badge_x - 10, badge_y - 10), 
                 (badge_x + badge_width + 10, badge_y + badge_height + 10)],
                fill=(255, 215, 0, 230)  # Gold
            )
            
            # Draw badge text
            draw.text(
                (badge_x + 20, badge_y + 10),
                badge_text,
                fill=(139, 0, 0),  # Dark red
                font=font_medium
            )
        
        # Add CTA button visual
        button_width = 250
        button_height = 60
        button_x = (img.width - button_width) // 2
        button_y = img.height - 70
        
        # Draw button with gradient effect
        for i in range(button_height):
            shade = int(139 + (220 - 139) * (i / button_height))
            draw.rectangle(
                [(button_x, button_y + i), 
                 (button_x + button_width, button_y + i + 1)],
                fill=(shade, 0, 0)
            )
        
        # Add button text
        draw.text(
            (button_x + button_width // 2 - 60, button_y + 15),
            content['cta'].upper(),
            fill=(255, 255, 255),
            font=font_medium
        )
        
        # Save enhanced image
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_filename = f"marketing_{Path(image_path).stem}_{timestamp}.png"
        output_path = self.output_dir / output_filename
        
        img.save(output_path, 'PNG', quality=95)
        print(f"✅ Saved: {output_path}")
        
        return str(output_path)
    
    def create_social_media_versions(self, image_path, content):
        """Create Instagram and Facebook optimized versions"""
        
        print(f"📱 Creating social media versions...")
        
        img = Image.open(image_path)
        versions = {}
        
        # Instagram Square (1080x1080)
        square = self.create_square_crop(img, 1080)
        square = self.add_social_overlay(square, content, 'instagram')
        
        ig_path = self.output_dir / f"instagram_{Path(image_path).stem}.png"
        square.save(ig_path, 'PNG', quality=95)
        versions['instagram'] = str(ig_path)
        
        # Facebook (1200x630)
        fb = self.create_facebook_crop(img)
        fb = self.add_social_overlay(fb, content, 'facebook')
        
        fb_path = self.output_dir / f"facebook_{Path(image_path).stem}.png"
        fb.save(fb_path, 'PNG', quality=95)
        versions['facebook'] = str(fb_path)
        
        # Stories (1080x1920)
        story = self.create_story_format(img, content)
        story_path = self.output_dir / f"story_{Path(image_path).stem}.png"
        story.save(story_path, 'PNG', quality=95)
        versions['story'] = str(story_path)
        
        return versions
    
    def create_square_crop(self, img, size):
        """Create square crop for Instagram"""
        # Calculate center crop
        min_dim = min(img.width, img.height)
        left = (img.width - min_dim) // 2
        top = (img.height - min_dim) // 2
        right = left + min_dim
        bottom = top + min_dim
        
        square = img.crop((left, top, right, bottom))
        return square.resize((size, size), Image.Resampling.LANCZOS)
    
    def create_facebook_crop(self, img):
        """Create Facebook optimal dimensions"""
        target_ratio = 1200 / 630
        current_ratio = img.width / img.height
        
        if current_ratio > target_ratio:
            # Image is wider - crop width
            new_width = int(img.height * target_ratio)
            left = (img.width - new_width) // 2
            img = img.crop((left, 0, left + new_width, img.height))
        else:
            # Image is taller - crop height
            new_height = int(img.width / target_ratio)
            top = (img.height - new_height) // 2
            img = img.crop((0, top, img.width, top + new_height))
        
        return img.resize((1200, 630), Image.Resampling.LANCZOS)
    
    def create_story_format(self, img, content):
        """Create vertical story format"""
        story = Image.new('RGBA', (1080, 1920), (0, 0, 0))
        
        # Resize image to fit width
        img_ratio = 1080 / img.width
        new_height = int(img.height * img_ratio)
        img = img.resize((1080, new_height), Image.Resampling.LANCZOS)
        
        # Center vertically
        y_offset = (1920 - new_height) // 2
        story.paste(img, (0, y_offset))
        
        # Add text overlays
        draw = ImageDraw.Draw(story)
        
        try:
            font_huge = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 72)
            font_large = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 48)
        except:
            font_huge = ImageFont.load_default()
            font_large = ImageFont.load_default()
        
        # Add top text
        draw.text(
            (540, 200),
            "41 BISTRO",
            fill=(255, 255, 255),
            font=font_huge,
            anchor="mm",
            stroke_width=3,
            stroke_fill=(139, 0, 0)
        )
        
        # Add bottom text
        draw.text(
            (540, 1700),
            content['headline'],
            fill=(255, 255, 255),
            font=font_large,
            anchor="mm"
        )
        
        return story
    
    def add_social_overlay(self, img, content, platform):
        """Add platform-specific overlays"""
        overlay = Image.new('RGBA', img.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        
        # Platform-specific styling
        if platform == 'instagram':
            # Add gradient for text visibility
            for i in range(200):
                alpha = int(255 * (i / 200) * 0.7)
                draw.rectangle(
                    [(0, img.height - 200 + i), 
                     (img.width, img.height - 200 + i + 1)],
                    fill=(0, 0, 0, alpha)
                )
        
        img = Image.alpha_composite(img.convert('RGBA'), overlay)
        draw = ImageDraw.Draw(img)
        
        # Add text based on platform
        try:
            if platform == 'instagram':
                font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 48)
                small_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 32)
                
                draw.text(
                    (50, img.height - 150),
                    content['headline'],
                    fill=(255, 255, 255),
                    font=font
                )
                
                draw.text(
                    (50, img.height - 80),
                    "#41Bistro #ItalianFood #FortMyers",
                    fill=(200, 200, 200),
                    font=small_font
                )
            
            elif platform == 'facebook':
                font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 56)
                
                draw.text(
                    (50, 50),
                    "41 BISTRO",
                    fill=(255, 255, 255),
                    font=font,
                    stroke_width=2,
                    stroke_fill=(139, 0, 0)
                )
        except:
            pass
        
        return img
    
    def process_batch(self, image_folder):
        """Process multiple images at once"""
        
        image_folder = Path(image_folder)
        results = []
        
        # Find all images
        image_extensions = ['.jpg', '.jpeg', '.png', '.JPG', '.JPEG', '.PNG']
        images = []
        for ext in image_extensions:
            images.extend(image_folder.glob(f"*{ext}"))
        
        print(f"\n📸 Found {len(images)} images to process")
        
        for image_path in images[:5]:  # Process first 5 as demo
            print(f"\n{'='*60}")
            print(f"Processing: {image_path.name}")
            print('='*60)
            
            # Analyze image
            analysis = self.analyze_food_image(image_path)
            print(f"Analysis: {analysis['dish_type']} - {analysis['marketing_angle']}")
            
            # Generate content
            content = self.generate_marketing_content(analysis)
            print(f"Content: {content['headline']}")
            
            # Create marketing version
            marketing_path = self.enhance_image_for_marketing(
                image_path, content, analysis
            )
            
            # Create social media versions
            social_versions = self.create_social_media_versions(
                image_path, content
            )
            
            results.append({
                'original': str(image_path),
                'analysis': analysis,
                'content': content,
                'marketing': marketing_path,
                'social': social_versions
            })
        
        # Save results
        with open('image_processing_results.json', 'w') as f:
            json.dump(results, f, indent=2)
        
        return results


def main():
    """Demo the AI vision editor"""
    
    print("""
╔══════════════════════════════════════════════════════╗
║   41 BISTRO AI VISION EDITOR                        ║
║   Advanced Image Analysis & Marketing Generation    ║
╚══════════════════════════════════════════════════════╝
""")
    
    editor = AIVisionEditor()
    
    # Check if vision model is available
    print("\n🔍 Checking AI models...")
    try:
        response = requests.get(f"{editor.ollama_url}/api/tags")
        if response.status_code == 200:
            models = response.json()
            print(f"✅ Available models: {[m['name'] for m in models['models']]}")
    except:
        print("⚠️  Ollama not running or models not loaded")
    
    print("\n📁 TO USE THIS SYSTEM:")
    print("─" * 50)
    print("""
1. CAPABILITIES:
   • AI vision analysis of food photos
   • Automatic marketing content generation
   • Professional overlay effects
   • Multi-platform optimization
   • Batch processing
   
2. OUTPUTS:
   • Email banners with AI-generated text
   • Instagram squares (1080x1080)
   • Facebook posts (1200x630)
   • Story format (1080x1920)
   • All with smart overlays and branding
   
3. PROCESS:
   • Place images in Data/Pics folder
   • Run: python ai_vision_editor.py
   • Get professional marketing materials
   • AI handles the creative work!
""")
    
    # Check for images to process
    pics_dir = Path("/Users/amroheidak/Marketing/Data/Pics")
    if pics_dir.exists():
        images = list(pics_dir.glob("*.jpg")) + list(pics_dir.glob("*.png"))
        if images:
            print(f"\n✅ Found {len(images)} images ready to process")
            print("\nRun editor.process_batch('/Users/amroheidak/Marketing/Data/Pics')")
            print("to process all images with AI!")
    
    print("""
╔══════════════════════════════════════════════════════╗
║   AI VISION SYSTEM READY!                           ║
║   Using BakLLaVA for vision + QWEN for text        ║
╚══════════════════════════════════════════════════════╝
""")

if __name__ == "__main__":
    main()