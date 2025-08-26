#!/usr/bin/env python3
"""
Setup script for DocuTalker offline mode
Helps users configure Ollama and download required models
"""

import utils.session
import os
import sys
import subprocess
import requests
from pathlib import Path

def check_ollama_installation():
    """Check if Ollama is installed and running"""
    print("🔍 Checking Ollama installation...")
    
    # Check if ollama command exists
    try:
        result = subprocess.run(['ollama', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Ollama is installed: {result.stdout.strip()}")
            return True
        else:
            print("❌ Ollama is installed but not working properly")
            return False
    except FileNotFoundError:
        print("❌ Ollama is not installed")
        return False

def check_ollama_running():
    """Check if Ollama service is running"""
    print("🔍 Checking if Ollama is running...")
    
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            print("✅ Ollama is running")
            return True
        else:
            print("❌ Ollama is not responding properly")
            return False
    except requests.exceptions.RequestException:
        print("❌ Ollama is not running")
        return False

def install_ollama():
    """Install Ollama"""
    print("📥 Installing Ollama...")
    
    system = sys.platform
    if system == "linux" or system == "linux2":
        # Linux installation
        try:
            subprocess.run([
                "curl", "-fsSL", "https://ollama.ai/install.sh", "|", "sh"
            ], shell=True, check=True)
            print("✅ Ollama installed successfully")
            return True
        except subprocess.CalledProcessError:
            print("❌ Failed to install Ollama")
            return False
    elif system == "darwin":
        # macOS installation
        try:
            subprocess.run([
                "curl", "-fsSL", "https://ollama.ai/install.sh", "|", "sh"
            ], shell=True, check=True)
            print("✅ Ollama installed successfully")
            return True
        except subprocess.CalledProcessError:
            print("❌ Failed to install Ollama")
            return False
    else:
        print("❌ Unsupported operating system")
        print("💡 Please install Ollama manually from: https://ollama.ai")
        return False

def start_ollama():
    """Start Ollama service"""
    print("🚀 Starting Ollama service...")
    
    try:
        subprocess.run(['ollama', 'serve'], start_new_session=True)
        print("✅ Ollama service started")
        return True
    except Exception as e:
        print(f"❌ Failed to start Ollama: {str(e)}")
        return False

def download_llama_model():
    """Download Llama2 model"""
    print("📥 Downloading Llama2 model (this may take a while)...")
    
    try:
        result = subprocess.run(['ollama', 'pull', 'llama2'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Llama2 model downloaded successfully")
            return True
        else:
            print(f"❌ Failed to download Llama2 model: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error downloading model: {str(e)}")
        return False

def test_offline_mode():
    """Test offline mode functionality"""
    print("🧪 Testing offline mode...")
    
    try:
        # Test model response
        result = subprocess.run([
            'ollama', 'run', 'llama2', 'Hello, this is a test.'
        ], capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0 and result.stdout.strip():
            print("✅ Offline mode test successful")
            return True
        else:
            print("❌ Offline mode test failed")
            return False
    except subprocess.TimeoutExpired:
        print("⚠️ Test timed out (this is normal for first run)")
        return True
    except Exception as e:
        print(f"❌ Test error: {str(e)}")
        return False

def update_env_file():
    """Update .env file to enable offline mode"""
    print("📝 Updating .env file...")
    
    env_file = Path(".env")
    if env_file.exists():
        # Read current content
        with open(env_file, 'r') as f:
            content = f.read()
        
        # Update OFFLINE_MODE
        if "OFFLINE_MODE=" in content:
            content = content.replace("OFFLINE_MODE=false", "OFFLINE_MODE=true")
        else:
            content += "\n# Offline Mode Configuration\nOFFLINE_MODE=true\n"
        
        # Write updated content
        with open(env_file, 'w') as f:
            f.write(content)
        
        print("✅ .env file updated")
    else:
        print("⚠️ .env file not found, please create one manually")
        print("Add: OFFLINE_MODE=true")

def main():
    """Main setup function"""
    print("🚀 DocuTalker Offline Mode Setup")
    print("=" * 50)
    
    # Check if Ollama is installed
    if not check_ollama_installation():
        print("\n📥 Installing Ollama...")
        if not install_ollama():
            print("❌ Setup failed. Please install Ollama manually from https://ollama.ai")
            return
    
    # Check if Ollama is running
    if not check_ollama_running():
        print("\n🚀 Starting Ollama...")
        if not start_ollama():
            print("❌ Failed to start Ollama. Please start it manually: ollama serve")
            return
    
    # Download Llama2 model
    print("\n📥 Downloading required model...")
    if not download_llama_model():
        print("❌ Failed to download model")
        return
    
    # Test offline mode
    print("\n🧪 Testing offline functionality...")
    if not test_offline_mode():
        print("⚠️ Test failed, but setup may still work")
    
    # Update environment
    print("\n📝 Updating configuration...")
    update_env_file()
    
    print("\n✅ Offline mode setup completed!")
    print("\n📋 Next steps:")
    print("1. Restart the DocuTalker application")
    print("2. Enable 'Offline Mode' in the sidebar")
    print("3. Upload and process your documents")
    print("\n💡 Note: First run may be slower as models load into memory")

if __name__ == "__main__":
    main()
