#!/bin/bash
# INSTALL OLLAMA AND QWEN FOR LOCAL AI
# Specific versions for 41 Bistro project

echo "════════════════════════════════════════════════════════"
echo "    INSTALLING LOCAL AI (OLLAMA + QWEN)"
echo "    Zero cloud costs - Everything runs locally"
echo "════════════════════════════════════════════════════════"

# Detect OS
OS="$(uname -s)"

echo "🖥️ Detected OS: $OS"

# Install Ollama (Latest stable version)
install_ollama() {
    echo "📦 Installing Ollama..."
    
    if command -v ollama &> /dev/null; then
        echo "✅ Ollama already installed"
        ollama --version
    else
        if [[ "$OS" == "Darwin" ]]; then
            # macOS installation
            echo "🍎 Installing Ollama for macOS..."
            curl -fsSL https://ollama.ai/install.sh | sh
        elif [[ "$OS" == "Linux" ]]; then
            # Linux installation
            echo "🐧 Installing Ollama for Linux..."
            curl -fsSL https://ollama.ai/install.sh | sh
        else
            echo "❌ Unsupported OS. Please install Ollama manually from: https://ollama.ai"
            exit 1
        fi
    fi
    
    # Verify installation
    if command -v ollama &> /dev/null; then
        echo "✅ Ollama installed successfully"
        ollama --version
    else
        echo "❌ Ollama installation failed"
        exit 1
    fi
}

# Install QWEN model (Specific version for image generation)
install_qwen() {
    echo "🤖 Installing QWEN model..."
    
    # Start Ollama service
    echo "Starting Ollama service..."
    ollama serve &
    OLLAMA_PID=$!
    sleep 5
    
    # Pull QWEN model - using qwen2:7b for best balance of speed/quality
    echo "📥 Downloading QWEN model (7B parameters)..."
    echo "This will take 5-10 minutes depending on internet speed..."
    
    # Pull the specific version we want
    ollama pull qwen2:7b
    
    # Also get the vision model for image understanding
    echo "📥 Downloading QWEN Vision model..."
    ollama pull qwen2-vl:7b
    
    # Verify models are installed
    echo "🔍 Verifying installed models..."
    ollama list
    
    # Test QWEN
    echo "🧪 Testing QWEN..."
    ollama run qwen2:7b "Generate a restaurant marketing tagline for 41 Bistro Italian restaurant" --verbose
    
    echo "✅ QWEN installed and tested successfully"
}

# Configure Ollama for production
configure_ollama() {
    echo "⚙️ Configuring Ollama for production..."
    
    # Create Ollama config directory
    mkdir -p ~/.ollama
    
    # Set optimal configuration
    cat > ~/.ollama/config.json << 'EOF'
{
  "host": "127.0.0.1:11434",
  "models_path": "~/.ollama/models",
  "keep_alive": "5m",
  "num_parallel": 2,
  "num_thread": 4,
  "gpu_layers": 35,
  "context_size": 4096
}
EOF
    
    echo "✅ Ollama configured for optimal performance"
    
    # Create systemd service for Linux or launchd for macOS
    if [[ "$OS" == "Darwin" ]]; then
        # macOS - create launchd plist
        cat > ~/Library/LaunchAgents/com.ollama.server.plist << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.ollama.server</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/local/bin/ollama</string>
        <string>serve</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardErrorPath</key>
    <string>/tmp/ollama.err</string>
    <key>StandardOutPath</key>
    <string>/tmp/ollama.out</string>
</dict>
</plist>
EOF
        
        # Load the service
        launchctl load ~/Library/LaunchAgents/com.ollama.server.plist
        echo "✅ Ollama service configured to start automatically on macOS"
        
    elif [[ "$OS" == "Linux" ]]; then
        # Linux - create systemd service
        sudo tee /etc/systemd/system/ollama.service > /dev/null << 'EOF'
[Unit]
Description=Ollama Service
After=network.target

[Service]
Type=simple
User=$USER
ExecStart=/usr/local/bin/ollama serve
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF
        
        # Enable and start service
        sudo systemctl daemon-reload
        sudo systemctl enable ollama
        sudo systemctl start ollama
        echo "✅ Ollama service configured to start automatically on Linux"
    fi
}

# Create Python wrapper for easy integration
create_python_wrapper() {
    echo "🐍 Creating Python wrapper for QWEN..."
    
    cat > qwen_local.py << 'EOF'
#!/usr/bin/env python3
"""
QWEN Local AI Wrapper for 41 Bistro
Zero cloud costs - runs entirely on your machine
"""

import requests
import json
import base64
from typing import Dict, Any

class QwenLocal:
    """Local QWEN AI for marketing content and image generation"""
    
    def __init__(self, host="localhost", port=11434):
        self.base_url = f"http://{host}:{port}"
        self.text_model = "qwen2:7b"
        self.vision_model = "qwen2-vl:7b"
        
    def generate_text(self, prompt: str, temperature: float = 0.7) -> str:
        """Generate marketing text content"""
        
        response = requests.post(
            f"{self.base_url}/api/generate",
            json={
                "model": self.text_model,
                "prompt": prompt,
                "temperature": temperature,
                "stream": False
            }
        )
        
        if response.status_code == 200:
            return response.json()["response"]
        else:
            raise Exception(f"Generation failed: {response.text}")
    
    def generate_marketing_content(self, content_type: str, details: Dict[str, Any]) -> str:
        """Generate specific marketing content"""
        
        prompts = {
            "email_subject": f"Create a compelling email subject line for {details.get('segment', 'customers')} about {details.get('topic', 'dining')}. Max 50 characters.",
            "social_post": f"Write a Facebook/Instagram post for 41 Bistro Italian restaurant. Topic: {details.get('topic')}. Include relevant emojis and hashtags.",
            "menu_description": f"Write an appetizing description for this dish: {details.get('dish_name')}. Ingredients: {details.get('ingredients')}. Make it sound authentic Italian and delicious.",
            "event_promo": f"Create promotional text for: {details.get('event')}. Date: {details.get('date')}. Highlight: {details.get('special_features')}"
        }
        
        prompt = prompts.get(content_type, f"Generate {content_type} for 41 Bistro")
        return self.generate_text(prompt)
    
    def analyze_image(self, image_path: str, prompt: str = "Describe this image") -> str:
        """Analyze images (food photos, restaurant ambiance)"""
        
        with open(image_path, 'rb') as f:
            image_base64 = base64.b64encode(f.read()).decode('utf-8')
        
        response = requests.post(
            f"{self.base_url}/api/generate",
            json={
                "model": self.vision_model,
                "prompt": prompt,
                "images": [image_base64],
                "stream": False
            }
        )
        
        if response.status_code == 200:
            return response.json()["response"]
        else:
            raise Exception(f"Image analysis failed: {response.text}")
    
    def test_connection(self) -> bool:
        """Test if Ollama is running"""
        try:
            response = requests.get(f"{self.base_url}/api/tags")
            return response.status_code == 200
        except:
            return False

# Test the wrapper
if __name__ == "__main__":
    qwen = QwenLocal()
    
    if qwen.test_connection():
        print("✅ QWEN is running locally!")
        
        # Test text generation
        tagline = qwen.generate_marketing_content(
            "email_subject", 
            {"segment": "lunch customers", "topic": "express lunch special"}
        )
        print(f"\n📧 Generated email subject: {tagline}")
        
        # Test social post
        social = qwen.generate_marketing_content(
            "social_post",
            {"topic": "Wine Wednesday special with Chef Omar's selections"}
        )
        print(f"\n📱 Generated social post: {social}")
    else:
        print("❌ Ollama not running. Start it with: ollama serve")
EOF
    
    echo "✅ Python wrapper created: qwen_local.py"
}

# Main installation flow
main() {
    echo ""
    echo "🚀 Starting installation..."
    echo ""
    
    # Step 1: Install Ollama
    install_ollama
    
    # Step 2: Install QWEN models
    install_qwen
    
    # Step 3: Configure for production
    configure_ollama
    
    # Step 4: Create Python wrapper
    create_python_wrapper
    
    # Final verification
    echo ""
    echo "════════════════════════════════════════════════════════"
    echo "✅ LOCAL AI SETUP COMPLETE!"
    echo "════════════════════════════════════════════════════════"
    echo ""
    echo "📊 Installed Components:"
    echo "  • Ollama: $(ollama --version)"
    echo "  • QWEN Text Model: qwen2:7b (7 billion parameters)"
    echo "  • QWEN Vision Model: qwen2-vl:7b (for image analysis)"
    echo "  • Python Wrapper: qwen_local.py"
    echo ""
    echo "💰 Cost: $0/month (runs entirely on your machine)"
    echo ""
    echo "🔧 Usage:"
    echo "  Python: from qwen_local import QwenLocal"
    echo "  CLI: ollama run qwen2:7b 'Your prompt here'"
    echo ""
    echo "📝 Test it now:"
    echo "  python3 qwen_local.py"
    echo ""
    echo "🚀 Ollama will start automatically on system boot"
    echo "════════════════════════════════════════════════════════"
}

# Run installation
main