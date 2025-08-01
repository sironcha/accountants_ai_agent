#!/usr/bin/env python3
"""
Environment setup script for Accountants AI Agent
Helps users create and configure their .env file
"""

import os
import shutil
from pathlib import Path

def create_env_file():
    """Create .env file from template if it doesn't exist"""
    env_template = Path("env.example")
    env_file = Path(".env")
    
    if env_file.exists():
        print("✅ .env file already exists!")
        return True
    
    if not env_template.exists():
        print("❌ env.example template not found!")
        return False
    
    try:
        # Copy template to .env
        shutil.copy(env_template, env_file)
        print("✅ Created .env file from template")
        return True
    except Exception as e:
        print(f"❌ Error creating .env file: {e}")
        return False

def validate_env_file():
    """Validate that required environment variables are set"""
    env_file = Path(".env")
    
    if not env_file.exists():
        print("❌ .env file not found!")
        return False
    
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    required_vars = ["OPENAI_API_KEY"]
    optional_vars = [
        "DATABASE_URL", "AGENT_MODEL", "AGENT_TEMPERATURE", "AGENT_MAX_TOKENS",
        "ENABLE_RAG", "ENABLE_CACHE"
    ]
    
    print("\n🔍 Validating environment variables...")
    
    # Check required variables
    missing_required = []
    for var in required_vars:
        value = os.getenv(var)
        if not value or value == "your_openai_api_key_here":
            missing_required.append(var)
        else:
            print(f"✅ {var}: {'*' * len(value)} (set)")
    
    # Check optional variables
    for var in optional_vars:
        value = os.getenv(var)
        if value:
            # Don't show passwords in output
            if "PASSWORD" in var or "DATABASE_URL" in var:
                print(f"✅ {var}: {'*' * len(value)} (set)")
            else:
                print(f"✅ {var}: {value}")
        else:
            print(f"⚠️  {var}: using default value")
    
    if missing_required:
        print(f"\n❌ Missing required environment variables: {', '.join(missing_required)}")
        return False
    
    print("\n✅ Environment validation complete!")
    return True

def print_setup_instructions():
    """Print setup instructions for the user"""
    print("\n" + "="*60)
    print("🚀 ACCOUNTANTS AI AGENT - ENVIRONMENT SETUP")
    print("="*60)
    
    print("\n📋 Required Configuration:")
    print("1. Get your OpenAI API key from: https://platform.openai.com/api-keys")
    print("2. Edit the .env file and replace 'your_openai_api_key_here' with your actual key")
    print("3. Review other settings and adjust as needed")
    
    print("\n🔧 Optional Configuration:")
    print("- DATABASE_URL: PostgreSQL connection string")
    print("- AGENT_MODEL: OpenAI model to use (default: gpt-4)")
    print("- AGENT_TEMPERATURE: Response creativity (0.0-1.0)")
    print("- ENABLE_RAG: Enable document processing (true/false)")
    print("- ENABLE_CACHE: Enable response caching (true/false)")
    
    print("\n📁 File Structure:")
    print("- .env: Your environment configuration (created)")
    print("- env.example: Template file (reference)")
    print("- config.py: Centralized configuration loader")
    
    print("\n🚀 Next Steps:")
    print("1. Update your OpenAI API key in .env")
    print("2. Run: docker-compose up --build")
    print("3. Access the application at: http://localhost:8501")
    
    print("\n📚 Documentation:")
    print("- README.md: Main documentation")
    print("- docs/FINE_TUNING_GUIDE.md: Fine-tuning guide")
    print("- docs/DOCUMENT_FINE_TUNING_GUIDE.md: Document processing guide")

def main():
    """Main setup function"""
    print("🔧 Accountants AI Agent - Environment Setup")
    print("=" * 50)
    
    # Create .env file
    if not create_env_file():
        return
    
    # Validate configuration
    if not validate_env_file():
        print("\n⚠️  Please update your .env file with the required values")
        print_setup_instructions()
        return
    
    # Print success message
    print("\n🎉 Environment setup complete!")
    print_setup_instructions()

if __name__ == "__main__":
    main() 