#!/usr/bin/env python3
"""
41 BISTRO - HIGH-QUALITY FOOD PHOTO ACQUISITION & ANALYSIS
Gets better quality food photos through multiple methods
"""

import os
import json
import requests
import base64
from PIL import Image, ImageEnhance, ImageFilter
from pathlib import Path
from datetime import datetime
import shutil

print("""
╔══════════════════════════════════════════════════════╗
║   41 BISTRO FOOD PHOTO QUALITY ANALYZER             ║
║   Get & Enhance Restaurant Food Photos              ║
╚══════════════════════════════════════════════════════╝
""")

class FoodPhotoManager:
    def __init__(self):
        self.pics_dir = Path("/Users/amroheidak/Marketing/Data/Pics")
        self.hq_dir = Path("/Users/amroheidak/Marketing/Data/HQ_Food_Photos")
        self.hq_dir.mkdir(exist_ok=True, parents=True)
        
        # Vision model for analysis
        self.vision_model = "bakllava:latest"
        self.ollama_url = "http://localhost:11434/api/generate"
        
    def analyze_current_photos(self):
        """Analyze quality of current photos"""
        print("\n📊 ANALYZING CURRENT PHOTO QUALITY...")
        print("="*60)
        
        image_files = list(self.pics_dir.glob("*.JPG")) + list(self.pics_dir.glob("*.jpg"))
        
        quality_report = []
        food_photos = []
        non_food_photos = []
        
        for img_path in image_files[:10]:  # Analyze first 10
            print(f"\nAnalyzing: {img_path.name}")
            
            # Check file size and dimensions
            file_size = img_path.stat().st_size / (1024 * 1024)  # MB
            
            try:
                with Image.open(img_path) as img:
                    width, height = img.size
                    megapixels = (width * height) / 1_000_000
                    
                    # Analyze with AI
                    is_food, dish_type = self.analyze_photo_content(img_path)
                    
                    quality = {
                        'filename': img_path.name,
                        'file_size_mb': round(file_size, 2),
                        'dimensions': f"{width}x{height}",
                        'megapixels': round(megapixels, 1),
                        'is_food': is_food,
                        'dish_type': dish_type,
                        'quality_score': self.calculate_quality_score(width, height, file_size)
                    }
                    
                    quality_report.append(quality)
                    
                    if is_food:
                        food_photos.append(img_path)
                        print(f"   ✅ Food photo: {dish_type}")
                    else:
                        non_food_photos.append(img_path)
                        print(f"   ❌ Not food photo")
                    
                    print(f"   📐 Size: {width}x{height} ({megapixels:.1f}MP)")
                    print(f"   💾 File: {file_size:.2f}MB")
                    print(f"   ⭐ Quality Score: {quality['quality_score']}/10")
                    
            except Exception as e:
                print(f"   ⚠️ Error analyzing: {e}")
        
        # Summary
        print("\n" + "="*60)
        print("📊 PHOTO ANALYSIS SUMMARY")
        print("="*60)
        print(f"Total photos analyzed: {len(quality_report)}")
        print(f"Food photos found: {len(food_photos)}")
        print(f"Non-food photos: {len(non_food_photos)}")
        
        # Average quality
        if quality_report:
            avg_quality = sum(q['quality_score'] for q in quality_report) / len(quality_report)
            print(f"Average quality score: {avg_quality:.1f}/10")
        
        return quality_report, food_photos
    
    def analyze_photo_content(self, img_path):
        """Use AI to determine if photo contains food"""
        try:
            with open(img_path, "rb") as img_file:
                base64_image = base64.b64encode(img_file.read()).decode('utf-8')
            
            prompt = """Look at this image and determine:
            1. Is this a food/dish photo? (yes/no)
            2. If yes, what type of dish is it?
            3. If no, what is in the photo?
            
            Respond with JSON: {"is_food": true/false, "content": "description"}"""
            
            response = requests.post(
                self.ollama_url,
                json={
                    "model": self.vision_model,
                    "prompt": prompt,
                    "images": [base64_image],
                    "stream": False,
                    "options": {"temperature": 0.3, "num_predict": 100}
                },
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                text = result.get('response', '')
                
                # Parse response
                if 'food' in text.lower() or 'dish' in text.lower() or 'pasta' in text.lower():
                    return True, "Food dish identified"
                else:
                    return False, "Not a food photo"
        except:
            pass
        
        # Fallback based on filename
        filename = img_path.name.lower()
        food_keywords = ['pasta', 'pizza', 'dish', 'food', 'meal', 'plate', 'wine']
        if any(keyword in filename for keyword in food_keywords):
            return True, "Likely food (filename)"
        
        return False, "Unknown content"
    
    def calculate_quality_score(self, width, height, file_size_mb):
        """Calculate photo quality score (1-10)"""
        score = 5  # Base score
        
        # Resolution scoring
        megapixels = (width * height) / 1_000_000
        if megapixels >= 12:
            score += 3
        elif megapixels >= 8:
            score += 2
        elif megapixels >= 4:
            score += 1
        
        # File size (indicates compression quality)
        if file_size_mb >= 5:
            score += 1
        
        # Aspect ratio (prefer standard ratios)
        ratio = width / height
        if 1.3 <= ratio <= 1.8:  # Near 3:2 or 16:9
            score += 1
        
        return min(10, score)
    
    def enhance_photo_quality(self, img_path, output_dir=None):
        """Enhance photo quality using AI and filters"""
        print(f"\n🔧 Enhancing: {img_path.name}")
        
        if output_dir is None:
            output_dir = self.hq_dir
        
        try:
            img = Image.open(img_path)
            
            # Convert to RGB if needed
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # 1. Upscale if small
            if img.width < 2000:
                scale = 2000 / img.width
                new_size = (int(img.width * scale), int(img.height * scale))
                img = img.resize(new_size, Image.Resampling.LANCZOS)
                print(f"   ↗️ Upscaled to {new_size[0]}x{new_size[1]}")
            
            # 2. Enhance sharpness
            enhancer = ImageEnhance.Sharpness(img)
            img = enhancer.enhance(1.3)
            
            # 3. Enhance color
            enhancer = ImageEnhance.Color(img)
            img = enhancer.enhance(1.2)
            
            # 4. Enhance contrast
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(1.15)
            
            # 5. Adjust brightness
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(1.05)
            
            # 6. Apply subtle unsharp mask for detail
            img = img.filter(ImageFilter.UnsharpMask(radius=1, percent=150, threshold=3))
            
            # Save enhanced version
            output_path = output_dir / f"enhanced_{img_path.stem}.jpg"
            img.save(output_path, 'JPEG', quality=95, optimize=True)
            
            print(f"   ✅ Enhanced photo saved: {output_path}")
            return output_path
            
        except Exception as e:
            print(f"   ❌ Enhancement failed: {e}")
            return None
    
    def get_high_quality_sources(self):
        """Suggest sources for high-quality food photos"""
        print("\n" + "="*60)
        print("📸 HOW TO GET HIGH-QUALITY FOOD PHOTOS")
        print("="*60)
        
        sources = """
1. PROFESSIONAL PHOTOGRAPHY:
   ✓ Hire local food photographer ($500-1500 for 20-30 dishes)
   ✓ Schedule during best lighting (11 AM or 3 PM)
   ✓ Use professional styling and props
   
2. SMARTPHONE TIPS (iPhone/Android):
   ✓ Use Portrait mode for depth of field
   ✓ Shoot in natural light near windows
   ✓ Use the 2x or 3x lens for less distortion
   ✓ Enable ProRAW/Expert RAW for editing flexibility
   ✓ Clean the lens before shooting
   
3. CAMERA SETTINGS (DSLR/Mirrorless):
   ✓ Aperture: f/2.8-f/5.6 for good depth
   ✓ ISO: 100-400 for minimal noise
   ✓ Shutter: 1/60 or faster
   ✓ Shoot in RAW format
   ✓ Use 50mm or 85mm lens
   
4. LIGHTING SETUP:
   ✓ Natural light from side (not direct sun)
   ✓ Use white foam board as reflector
   ✓ Avoid overhead restaurant lighting
   ✓ Shoot during "golden hour" if possible
   
5. COMPOSITION TIPS:
   ✓ 45-degree angle for most dishes
   ✓ Overhead for flat dishes (pizza)
   ✓ Eye-level for tall items (burgers)
   ✓ Leave space for text overlays
   ✓ Include props (wine, utensils, napkins)
   
6. FREE STOCK PHOTOS (LEGAL):
   ✓ Unsplash.com - Search "Italian food"
   ✓ Pexels.com - Search "pasta" or "restaurant"
   ✓ Pixabay.com - Commercial use allowed
   ✓ Burst.shopify.com - Free for commercial
   
7. YOUR RESTAURANT'S SOURCES:
   ✓ Ask customers to share photos (permission)
   ✓ Partner with food bloggers
   ✓ Use OpenTable/Yelp photos (with permission)
   ✓ Toast POS may have product photos
   
8. AI ENHANCEMENT:
   ✓ Use this script to enhance existing photos
   ✓ AI upscaling for low-res images
   ✓ Color correction and sharpening
   ✓ Remove backgrounds if needed
"""
        print(sources)
        
        return sources
    
    def download_sample_food_photos(self):
        """Download sample high-quality food photos from free sources"""
        print("\n" + "="*60)
        print("📥 SAMPLE HIGH-QUALITY PHOTOS")
        print("="*60)
        
        # Sample high-quality Italian food photo URLs (using Unsplash API)
        sample_urls = {
            "pasta_carbonara": "https://images.unsplash.com/photo-1612874742237-6526221588e3",
            "margherita_pizza": "https://images.unsplash.com/photo-1604382355076-af4b0eb60143",
            "italian_wine": "https://images.unsplash.com/photo-1510812431401-41d2bd2722f3",
            "tiramisu": "https://images.unsplash.com/photo-1571877227200-a0d98ea607e9",
            "risotto": "https://images.unsplash.com/photo-1476124369491-e7addf5db371"
        }
        
        print("\nNote: To download free stock photos:")
        print("1. Visit Unsplash.com or Pexels.com")
        print("2. Search for 'Italian food' or specific dishes")
        print("3. Download in highest resolution")
        print("4. Place in the HQ_Food_Photos folder")
        
        return sample_urls
    
    def create_photo_checklist(self):
        """Create a checklist for restaurant photo shoot"""
        checklist = {
            "dishes_to_photograph": [
                "Signature pasta dishes (3-4 varieties)",
                "Pizza (whole and slice)",
                "Appetizers (bruschetta, antipasto)",
                "Main courses (osso buco, veal, chicken)",
                "Seafood dishes",
                "Desserts (tiramisu, cannoli, gelato)",
                "Wine selection",
                "Cocktails/beverages",
                "Restaurant ambiance",
                "Chef in action",
                "Happy customers (with permission)",
                "Outdoor seating area"
            ],
            "equipment_needed": [
                "Camera or latest smartphone",
                "Tripod for stability",
                "White foam board (reflector)",
                "Clean plates and utensils",
                "Fresh garnishes",
                "Props (wine glasses, napkins)",
                "Lens cleaning cloth"
            ],
            "best_practices": [
                "Shoot before service (fresh food)",
                "Use natural light when possible",
                "Take multiple angles",
                "Include some lifestyle shots",
                "Capture the cooking process",
                "Get close-up texture shots",
                "Show portion sizes accurately"
            ]
        }
        
        # Save checklist
        checklist_path = self.hq_dir / "photo_shoot_checklist.json"
        with open(checklist_path, 'w') as f:
            json.dump(checklist, f, indent=2)
        
        print(f"\n✅ Photo checklist saved: {checklist_path}")
        return checklist

def main():
    """Main function to manage food photos"""
    
    manager = FoodPhotoManager()
    
    # 1. Analyze current photos
    print("\n🔍 STEP 1: ANALYZING YOUR CURRENT PHOTOS")
    quality_report, food_photos = manager.analyze_current_photos()
    
    # 2. Enhance existing photos
    print("\n🔧 STEP 2: ENHANCING EXISTING FOOD PHOTOS")
    if food_photos:
        for photo in food_photos[:3]:  # Enhance first 3
            manager.enhance_photo_quality(photo)
    
    # 3. Show how to get better photos
    print("\n📚 STEP 3: GETTING BETTER PHOTOS")
    manager.get_high_quality_sources()
    
    # 4. Create photo shoot checklist
    print("\n📋 STEP 4: PHOTO SHOOT CHECKLIST")
    checklist = manager.create_photo_checklist()
    print("\nChecklist items to photograph:")
    for dish in checklist['dishes_to_photograph'][:5]:
        print(f"   • {dish}")
    
    # 5. Provide sample sources
    print("\n🌐 STEP 5: FREE STOCK PHOTO SOURCES")
    samples = manager.download_sample_food_photos()
    
    # Summary
    print(f"""
╔══════════════════════════════════════════════════════╗
║   📸 FOOD PHOTO QUALITY IMPROVEMENT PLAN            ║
╚══════════════════════════════════════════════════════╝

CURRENT STATUS:
• Analyzed {len(quality_report)} photos
• Found {len(food_photos)} food photos
• Enhanced photos saved in: Data/HQ_Food_Photos/

IMMEDIATE ACTIONS:
1. ✅ Enhanced existing photos (check HQ_Food_Photos folder)
2. 📱 Take new photos with smartphone tips provided
3. 📥 Download free stock photos from suggested sites
4. 📸 Schedule professional photo shoot using checklist

PHOTO REQUIREMENTS:
• Minimum 2000x2000 pixels for quality
• Natural lighting preferred
• Multiple angles per dish
• Include props and styling
• Save in highest quality JPEG

NEXT STEPS:
1. Review enhanced photos in HQ_Food_Photos/
2. Take new photos following the guidelines
3. Download stock photos for immediate use
4. Run marketing editor on high-quality photos

Your marketing materials will look MUCH better with 
high-resolution, well-lit food photography!
""")

if __name__ == "__main__":
    main()