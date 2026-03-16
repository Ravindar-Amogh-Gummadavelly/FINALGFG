import google.generativeai as genai
import os
from config import settings

keys = {
    "PRIMARY_KEY": settings.GOOGLE_API_KEY,
    "CHAT_KEY": settings.GOOGLE_API_KEY_CHAT
}

# Add 'models/' prefix to match the list_models output format
models_to_test = [
    "models/gemini-2.0-flash",
    "models/gemini-1.5-flash",
    "models/gemini-1.5-pro",
    "models/gemini-1.5-flash-8b",
    "models/gemini-flash-latest",
    "models/gemini-pro-latest"
]

print("Starting Quota Check...")

for key_name, key_val in keys.items():
    if not key_val:
        print(f"\n[{key_name}] SKIPPED (Not configured)")
        continue
        
    print(f"\n[{key_name}] Testing key starting with: {key_val[:8]}...")
    genai.configure(api_key=key_val)
    
    for model_id in models_to_test:
        try:
            model = genai.GenerativeModel(model_id)
            # Short generation to test quota without wasting tokens
            response = model.generate_content("hello", generation_config={"max_output_tokens": 5})
            print(f"  {model_id}: SUCCESS")
        except Exception as e:
            error_str = str(e)
            if "429" in error_str or "quota" in error_str.lower():
                print(f"  {model_id}: QUOTA EXCEEDED (429)")
            elif "404" in error_str or "not found" in error_str.lower():
                print(f"  {model_id}: NOT FOUND (404)")
            else:
                print(f"  {model_id}: ERROR - {error_str[:100]}")
