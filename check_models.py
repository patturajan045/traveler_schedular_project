import os
import google.generativeai as genai
from dotenv import load_dotenv

# Load your API key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("❌ Error: API Key not found in .env file")
else:
    print(f"🔑 Using API Key: {api_key[:10]}...")
    
    try:
        genai.configure(api_key=api_key)
        print("\n🔍 Checking available models for your key...")
        
        found_any = False
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(f"✅ FOUND: {m.name}")
                found_any = True
        
        if not found_any:
            print("❌ No models found! Your API key might be invalid or has no access.")
            
    except Exception as e:
        print(f"❌ Error connecting to Google: {e}")