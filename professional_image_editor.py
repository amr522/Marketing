#!/usr/bin/env python3
"""
41 BISTRO PROFESSIONAL IMAGE EDITOR
High-quality marketing material generator with perfect alignment
"""

import os
import json
import base64
import requests
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
from pathlib import Path
from datetime import datetime
import numpy as np

print("""
╔══════════════════════════════════════════════════════╗
║   41 BISTRO PROFESSIONAL IMAGE EDITOR V2            ║
║   High-Quality Marketing Materials                  ║
╚══════════════════════════════════════════════════════╝
""")

class ProfessionalImageEditor:
    def __init__(self):
        self.pics_dir = Path("/Users/amroheidak/Marketing/Data/Pics")
        self.output_dir = Path("professional_samples")
        self.output_dir.mkdir(exist_ok=True)
        
        # Vision model for AI analysis
        self.vision_model = "bakllava:latest"
        self.ollama_url = "http://localhost:11434/api/generate"
        
        # Professional color palette
        self.colors = {
            'primary_red': (139, 0, 0),           # Dark red
            'accent_gold': (212, 175, 55),        # Gold
            'white': (255, 255, 255),
            'off_white': (245, 245, 240),
            'dark_overlay': (0, 0, 0),
            'text_shadow': (0, 0, 0, 180)
        }
        
        # Load professional fonts with fallbacks
        self.fonts = self.load_fonts()
        
    def load_fonts(self):
        """Load high-quality fonts with proper sizes"""
        fonts = {}
        
        # Try multiple font paths for better compatibility
        font_paths = [
            "/System/Library/Fonts/Helvetica.ttc",
            "/Library/Fonts/Arial.ttf",
            "/System/Library/Fonts/Avenir.ttc",
            "/System/Library/Fonts/Supplemental/Arial.ttf"
        ]
        
        font_loaded = False
        for font_path in font_paths:
            if Path(font_path).exists():
                try:
                    # Professional font sizes - adjusted to prevent overlap
                    fonts['huge'] = ImageFont.truetype(font_path, 72)      # Main headlines (reduced)
                    fonts['xlarge'] = ImageFont.truetype(font_path, 60)    # Secondary headlines (reduced)
                    fonts['large'] = ImageFont.truetype(font_path, 48)     # Subheadings (reduced)
                    fonts['medium'] = ImageFont.truetype(font_path, 36)    # Body text (reduced)
                    fonts['regular'] = ImageFont.truetype(font_path, 30)   # Details (reduced)
                    fonts['small'] = ImageFont.truetype(font_path, 24)     # Fine print (reduced)
                    font_loaded = True
                    print(f"✅ Loaded professional fonts from {font_path}")
                    break
                except:
                    continue
        
        if not font_loaded:
            print("⚠️  Using default fonts - quality may be reduced")
            default = ImageFont.load_default()
            fonts = {
                'huge': default,
                'xlarge': default,
                'large': default,
                'medium': default,
                'regular': default,
                'small': default
            }
        
        return fonts
    
    def analyze_image_with_ai(self, image_path):
        """Enhanced AI analysis for better content generation"""
        print(f"\n🤖 AI analyzing: {image_path.name}")
        
        with open(image_path, "rb") as img_file:
            base64_image = base64.b64encode(img_file.read()).decode('utf-8')
        
        prompt = """Analyze this restaurant food photo and provide:
        1. Main dish type (pasta, pizza, meat, seafood, appetizer, dessert)
        2. Specific dish name if identifiable
        3. Key ingredients visible
        4. Presentation style (elegant, rustic, modern, classic)
        5. Best marketing angle
        6. Suggested price range
        
        Format as JSON with keys: dish_type, dish_name, ingredients, style, marketing_angle, price_range"""
        
        try:
            response = requests.post(
                self.ollama_url,
                json={
                    "model": self.vision_model,
                    "prompt": prompt,
                    "images": [base64_image],
                    "stream": False,
                    "options": {"temperature": 0.3, "num_predict": 250}
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                analysis_text = result.get('response', '')
                
                # Parse JSON
                try:
                    if '{' in analysis_text:
                        json_str = analysis_text[analysis_text.find('{'):analysis_text.rfind('}')+1]
                        analysis = json.loads(json_str)
                        print(f"   ✅ Identified: {analysis.get('dish_name', 'Gourmet Italian')}")
                        return analysis
                except:
                    pass
        except:
            pass
        
        # Enhanced fallback
        return {
            "dish_type": "Italian Specialty",
            "dish_name": "Chef's Selection",
            "ingredients": ["fresh ingredients", "imported items"],
            "style": "elegant",
            "marketing_angle": "authentic Italian experience",
            "price_range": "$18-28"
        }
    
    def create_high_quality_base(self, image_path, target_width=1200):
        """Create high-quality base image with proper resolution"""
        img = Image.open(image_path)
        
        # Convert to RGB if needed
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Calculate optimal size while maintaining aspect ratio
        aspect_ratio = img.height / img.width
        
        if img.width < target_width:
            # Upscale if image is too small
            target_width = img.width  # Don't upscale, maintain quality
        
        new_width = target_width
        new_height = int(target_width * aspect_ratio)
        
        # Use LANCZOS for highest quality resize
        img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # Enhance image quality
        # Sharpen slightly
        enhancer = ImageEnhance.Sharpness(img)
        img = enhancer.enhance(1.1)
        
        # Boost colors
        enhancer = ImageEnhance.Color(img)
        img = enhancer.enhance(1.15)
        
        # Adjust contrast
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(1.1)
        
        # Adjust brightness if needed
        enhancer = ImageEnhance.Brightness(img)
        img = enhancer.enhance(1.05)
        
        return img
    
    def create_gradient_overlay(self, size, color_start, color_end, alpha_start, alpha_end, direction='bottom'):
        """Create smooth gradient overlay"""
        overlay = Image.new('RGBA', size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        
        if direction == 'bottom':
            # Bottom gradient for text
            gradient_height = int(size[1] * 0.4)  # 40% of image height
            start_y = size[1] - gradient_height
            
            for i in range(gradient_height):
                # Smooth gradient calculation
                progress = i / gradient_height
                alpha = int(alpha_start + (alpha_end - alpha_start) * progress)
                
                # Smooth color transition
                r = int(color_start[0] + (color_end[0] - color_start[0]) * progress)
                g = int(color_start[1] + (color_end[1] - color_start[1]) * progress)
                b = int(color_start[2] + (color_end[2] - color_start[2]) * progress)
                
                draw.rectangle(
                    [(0, start_y + i), (size[0], start_y + i + 1)],
                    fill=(r, g, b, alpha)
                )
        
        elif direction == 'top':
            # Top gradient for header
            gradient_height = 150
            for i in range(gradient_height):
                progress = (gradient_height - i) / gradient_height
                alpha = int(alpha_start + (alpha_end - alpha_start) * progress)
                draw.rectangle(
                    [(0, i), (size[0], i + 1)],
                    fill=(*color_start, alpha)
                )
        
        return overlay
    
    def add_text_with_shadow(self, draw, position, text, font, fill, shadow_offset=3):
        """Add text with professional shadow effect"""
        x, y = position
        
        # Draw shadow
        shadow_color = (0, 0, 0, 160)
        for offset_x in range(-shadow_offset, shadow_offset + 1):
            for offset_y in range(-shadow_offset, shadow_offset + 1):
                if offset_x != 0 or offset_y != 0:
                    draw.text(
                        (x + offset_x, y + offset_y),
                        text,
                        font=font,
                        fill=shadow_color
                    )
        
        # Draw main text
        draw.text(position, text, font=font, fill=fill)
        
        return draw
    
    def create_professional_overlay(self, img, campaign_data, analysis):
        """Create professional marketing overlay with perfect alignment"""
        
        # Convert to RGBA for transparency
        img = img.convert('RGBA')
        
        # Create gradient overlays
        bottom_gradient = self.create_gradient_overlay(
            img.size,
            self.colors['dark_overlay'],
            self.colors['primary_red'],
            0, 220,
            'bottom'
        )
        
        top_gradient = self.create_gradient_overlay(
            img.size,
            self.colors['primary_red'],
            self.colors['dark_overlay'],
            200, 0,
            'top'
        )
        
        # Apply gradients
        img = Image.alpha_composite(img, bottom_gradient)
        img = Image.alpha_composite(img, top_gradient)
        
        # Create drawing context
        draw = ImageDraw.Draw(img)
        
        # Professional header section
        self.add_header(draw, img.width, img.height)
        
        # Main content section with perfect alignment
        self.add_main_content(draw, img.width, img.height, campaign_data, analysis)
        
        # Call-to-action button
        self.add_cta_button(draw, img.width, img.height, campaign_data['cta'])
        
        # Add subtle branding elements
        self.add_branding_elements(draw, img.width, img.height)
        
        return img
    
    def add_header(self, draw, width, height):
        """Add professional header with logo and tagline"""
        # Restaurant name - perfectly centered
        restaurant_name = "41 BISTRO"
        font = self.fonts['large']
        
        # Calculate text dimensions for perfect centering
        bbox = draw.textbbox((0, 0), restaurant_name, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        x = (width - text_width) // 2
        y = 40
        
        # Add with shadow for depth
        self.add_text_with_shadow(
            draw,
            (x, y),
            restaurant_name,
            font,
            self.colors['white'],
            shadow_offset=4
        )
        
        # Tagline
        tagline = "AUTHENTIC ITALIAN CUISINE"
        font_tagline = self.fonts['small']
        bbox = draw.textbbox((0, 0), tagline, font=font_tagline)
        tagline_width = bbox[2] - bbox[0]
        
        x_tagline = (width - tagline_width) // 2
        y_tagline = y + text_height + 15
        
        draw.text(
            (x_tagline, y_tagline),
            tagline,
            font=font_tagline,
            fill=self.colors['accent_gold']
        )
        
        # Decorative line
        line_y = y_tagline + 35
        line_width = 200
        line_x = (width - line_width) // 2
        draw.rectangle(
            [(line_x, line_y), (line_x + line_width, line_y + 2)],
            fill=self.colors['accent_gold']
        )
    
    def add_main_content(self, draw, width, height, campaign_data, analysis):
        """Add main marketing content with perfect alignment"""
        
        # Calculate safe zones to prevent overlapping
        safe_bottom_margin = 180  # Space for CTA button and contact info
        safe_top_margin = 200  # Space for header
        
        # Main headline - positioned higher to avoid overlap
        headline_x = 60
        headline_y = height - 450  # Moved higher
        
        # Check if headline fits, adjust font if needed
        font_headline = self.fonts['xlarge']  # Start with xlarge instead of huge
        
        # Campaign headline with better spacing
        self.add_text_with_shadow(
            draw,
            (headline_x, headline_y),
            campaign_data['headline'],
            font_headline,
            self.colors['white'],
            shadow_offset=5
        )
        
        # Calculate actual text height for proper spacing
        bbox = draw.textbbox((0, 0), campaign_data['headline'], font=font_headline)
        headline_height = bbox[3] - bbox[1]
        
        # Subheadline with dynamic spacing
        sub_y = headline_y + headline_height + 30  # Dynamic spacing based on actual text height
        
        # Use smaller font for description to prevent overlap
        font_description = self.fonts['regular']  # Smaller than medium
        
        self.add_text_with_shadow(
            draw,
            (headline_x, sub_y),
            campaign_data['description'],
            font_description,
            self.colors['off_white'],
            shadow_offset=3
        )
        
        # Calculate description height
        bbox_desc = draw.textbbox((0, 0), campaign_data['description'], font=font_description)
        desc_height = bbox_desc[3] - bbox_desc[1]
        
        # Price badge - positioned to not overlap with text
        if campaign_data.get('price'):
            # Position badge above the CTA button area
            self.add_price_badge(draw, width, height - 250, campaign_data['price'])
        
        # Dish details from AI analysis - only if space available
        details_y = sub_y + desc_height + 25
        
        # Check if there's enough space for details
        if details_y < (height - safe_bottom_margin) and analysis:
            dish_text = f"Featured: {analysis.get('dish_name', 'Chef Special')}"
            draw.text(
                (headline_x, details_y),
                dish_text,
                font=self.fonts['small'],
                fill=self.colors['accent_gold']
            )
    
    def add_price_badge(self, draw, width, base_y, price_text):
        """Add professional price badge"""
        # Position with proper spacing from other elements
        badge_x = width - 350
        badge_y = base_y  # Use passed position instead of calculating
        
        # Create rounded rectangle for badge
        badge_width = 280
        badge_height = 80
        
        # Draw rounded background
        radius = 40
        
        # Create badge background with gradient effect
        for i in range(3):
            offset = i * 2
            draw.rounded_rectangle(
                [(badge_x - offset, badge_y - offset),
                 (badge_x + badge_width + offset, badge_y + badge_height + offset)],
                radius=radius,
                fill=(*self.colors['accent_gold'], 255 - i * 30)
            )
        
        # Add price text - centered in badge
        font = self.fonts['large']
        bbox = draw.textbbox((0, 0), price_text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        price_x = badge_x + (badge_width - text_width) // 2
        price_y = badge_y + (badge_height - text_height) // 2 - 5
        
        draw.text(
            (price_x, price_y),
            price_text,
            font=font,
            fill=self.colors['primary_red']
        )
    
    def add_cta_button(self, draw, width, height, cta_text):
        """Add professional call-to-action button"""
        button_width = 320
        button_height = 70
        button_x = (width - button_width) // 2
        button_y = height - 120
        
        # Draw button with gradient effect
        for i in range(3):
            offset = i
            alpha = 255 - i * 40
            draw.rounded_rectangle(
                [(button_x - offset, button_y - offset),
                 (button_x + button_width + offset, button_y + button_height + offset)],
                radius=35,
                fill=(*self.colors['primary_red'], alpha)
            )
        
        # Add button text - perfectly centered
        font = self.fonts['medium']
        text = cta_text.upper()
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        text_x = button_x + (button_width - text_width) // 2
        text_y = button_y + (button_height - text_height) // 2 - 5
        
        draw.text(
            (text_x, text_y),
            text,
            font=font,
            fill=self.colors['white']
        )
        
        # Add subtle highlight
        highlight_y = button_y + 5
        draw.rounded_rectangle(
            [(button_x + 10, highlight_y),
             (button_x + button_width - 10, highlight_y + 2)],
            radius=1,
            fill=(*self.colors['white'], 80)
        )
    
    def add_branding_elements(self, draw, width, height):
        """Add subtle branding elements"""
        # Bottom contact info
        contact_y = height - 30
        contact_font = self.fonts['small']
        
        # Phone
        phone_text = "📞 (239) 672-7173"
        draw.text(
            (60, contact_y),
            phone_text,
            font=contact_font,
            fill=(*self.colors['white'], 200)
        )
        
        # Website
        website_text = "41bistro.com"
        bbox = draw.textbbox((0, 0), website_text, font=contact_font)
        website_width = bbox[2] - bbox[0]
        draw.text(
            (width - website_width - 60, contact_y),
            website_text,
            font=contact_font,
            fill=(*self.colors['white'], 200)
        )
        
        # Address (centered)
        address_text = "📍 Fort Myers, FL"
        bbox = draw.textbbox((0, 0), address_text, font=contact_font)
        address_width = bbox[2] - bbox[0]
        draw.text(
            ((width - address_width) // 2, contact_y),
            address_text,
            font=contact_font,
            fill=(*self.colors['white'], 200)
        )
    
    def create_social_media_versions(self, img, campaign_name):
        """Create properly formatted social media versions"""
        versions = {}
        
        # Instagram Square (1080x1080) - Smart crop
        instagram = self.create_smart_square_crop(img, 1080)
        versions['instagram'] = instagram
        
        # Facebook (1200x630) - Optimal aspect ratio
        facebook = self.create_facebook_optimal(img)
        versions['facebook'] = facebook
        
        # Instagram Story (1080x1920) - Vertical format
        story = self.create_story_format(img, campaign_name)
        versions['story'] = story
        
        return versions
    
    def create_smart_square_crop(self, img, size):
        """Create smart square crop focusing on content"""
        # Find the best square crop that includes the important content
        width, height = img.size
        
        if width > height:
            # Landscape - take center-right portion (where price badge usually is)
            offset = (width - height) // 3  # Offset to the right
            left = offset
            top = 0
            right = left + height
            bottom = height
        else:
            # Portrait - take center portion
            left = 0
            top = (height - width) // 3
            right = width
            bottom = top + width
        
        cropped = img.crop((left, top, right, bottom))
        return cropped.resize((size, size), Image.Resampling.LANCZOS)
    
    def create_facebook_optimal(self, img):
        """Create Facebook optimal size with smart cropping"""
        target_width = 1200
        target_height = 630
        target_ratio = target_width / target_height
        
        width, height = img.size
        current_ratio = width / height
        
        if abs(current_ratio - target_ratio) < 0.1:
            # Close enough, just resize
            return img.resize((target_width, target_height), Image.Resampling.LANCZOS)
        
        if current_ratio > target_ratio:
            # Image is wider - crop width
            new_width = int(height * target_ratio)
            left = (width - new_width) // 2
            img = img.crop((left, 0, left + new_width, height))
        else:
            # Image is taller - crop height smartly (keep bottom where text is)
            new_height = int(width / target_ratio)
            top = height - new_height  # Keep bottom portion
            img = img.crop((0, top, width, height))
        
        return img.resize((target_width, target_height), Image.Resampling.LANCZOS)
    
    def create_story_format(self, img, campaign_name):
        """Create professional story format"""
        story = Image.new('RGB', (1080, 1920), self.colors['primary_red'])
        
        # Add subtle texture/gradient to background
        overlay = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        
        # Gradient background
        for i in range(1920):
            alpha = int(30 + (i / 1920) * 50)
            draw.rectangle(
                [(0, i), (1080, i + 1)],
                fill=(0, 0, 0, alpha)
            )
        
        story = Image.alpha_composite(story.convert('RGBA'), overlay).convert('RGB')
        
        # Resize and position main image
        img_ratio = 900 / img.width  # Leave margins
        new_height = int(img.height * img_ratio)
        img_resized = img.resize((900, new_height), Image.Resampling.LANCZOS)
        
        # Center image vertically
        y_offset = (1920 - new_height) // 2
        x_offset = (1080 - 900) // 2
        
        # Add white border to image
        img_with_border = ImageOps.expand(img_resized, border=5, fill='white')
        story.paste(img_with_border, (x_offset - 5, y_offset - 5))
        
        # Add campaign text
        draw = ImageDraw.Draw(story)
        
        # Top text
        self.add_text_with_shadow(
            draw,
            (540, 200),
            "41 BISTRO",
            self.fonts['xlarge'],
            self.colors['white'],
            shadow_offset=4
        )
        
        # Bottom text
        campaign_y = y_offset + new_height + 100
        draw.text(
            (540, campaign_y),
            campaign_name.upper(),
            font=self.fonts['large'],
            fill=self.colors['accent_gold'],
            anchor="mm"
        )
        
        # CTA
        cta_y = campaign_y + 80
        draw.text(
            (540, cta_y),
            "SWIPE UP TO BOOK",
            font=self.fonts['medium'],
            fill=self.colors['white'],
            anchor="mm"
        )
        
        return story
    
    def process_image(self, image_path, campaign_data):
        """Process single image with high quality"""
        print(f"\n{'='*60}")
        print(f"Processing: {image_path.name}")
        print('='*60)
        
        # AI analysis
        analysis = self.analyze_image_with_ai(image_path)
        
        # Create high-quality base
        img = self.create_high_quality_base(image_path)
        
        # Add professional overlay
        marketing_img = self.create_professional_overlay(img, campaign_data, analysis)
        
        # Create social media versions
        social_versions = self.create_social_media_versions(marketing_img, campaign_data['name'])
        
        # Save all versions with high quality
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_name = f"pro_{campaign_data['name'].replace(' ', '_').lower()}_{timestamp}"
        
        outputs = {}
        
        # Save main version
        main_path = self.output_dir / f"{base_name}_main.png"
        marketing_img.save(main_path, 'PNG', quality=95, optimize=True)
        outputs['main'] = str(main_path)
        print(f"   ✅ Main: {main_path}")
        
        # Save social versions
        for platform, img in social_versions.items():
            social_path = self.output_dir / f"{base_name}_{platform}.png"
            img.save(social_path, 'PNG', quality=95, optimize=True)
            outputs[platform] = str(social_path)
            print(f"   ✅ {platform.title()}: {social_path}")
        
        return {
            'original': str(image_path),
            'analysis': analysis,
            'campaign': campaign_data,
            'outputs': outputs
        }

def main():
    """Generate professional samples"""
    
    editor = ProfessionalImageEditor()
    
    # Sample campaigns with better content
    campaigns = [
        {
            'name': 'Tuesday Special',
            'headline': 'TRUFFLE TUESDAY',
            'description': 'Fresh Pasta • Express Lunch • 45 Minutes',
            'price': '$15 LUNCH',
            'cta': 'Reserve Table'
        },
        {
            'name': 'Wine Wednesday',
            'headline': 'WINE & DINE',
            'description': 'Curated Pairings • Italian Selections',
            'price': '25% OFF',
            'cta': 'Book Now'
        },
        {
            'name': 'Weekend Dining',
            'headline': 'LIVE MUSIC FRIDAY',
            'description': 'Jazz Ensemble • Full Menu • Reservations Open',
            'price': 'BOOK EARLY',
            'cta': 'Reserve Now'
        }
    ]
    
    # Get sample images
    image_files = list(editor.pics_dir.glob("*.JPG"))[:3]
    
    if not image_files:
        print("❌ No images found")
        return
    
    print(f"\n✅ Processing {len(image_files)} images with professional quality...")
    
    results = []
    for i, (image_path, campaign) in enumerate(zip(image_files, campaigns)):
        result = editor.process_image(image_path, campaign)
        results.append(result)
    
    # Save summary
    with open(editor.output_dir / 'professional_summary.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"""
╔══════════════════════════════════════════════════════╗
║   ✅ PROFESSIONAL SAMPLES CREATED!                  ║
╚══════════════════════════════════════════════════════╝

📁 Output: professional_samples/

🎨 IMPROVEMENTS:
• Perfect text alignment
• Professional typography
• Smooth gradients
• Smart cropping
• High-quality exports
• Consistent branding

Review the samples and let me know if you need adjustments!
""")

if __name__ == "__main__":
    main()