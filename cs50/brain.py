import os
from google import genai
from google.genai import types
import json


# REPLACE the "your_key_here" with your actual long string from AI Studio
client = genai.Client(api_key="AIzaSyBqqZyBiUsFYb77M4AWKhixOLuoVgD4CVI")

def get_next_action(user_goal, elements_text):
    MODEL_ID = "gemini-3.1-flash-lite"  # Use the latest available model
# 1. Initialize the modern Client
# It automatically looks for the GEMINI_API_KEY environment variable
    prompt = f"""
    You are an autonomous web agent. 
    GOAL: {user_goal}
    
    CURRENT PAGE ELEMENTS:
    {elements_text}
    
    Choose the best element to interact with.
    RESPONSE FORMAT (JSON ONLY):
    {{
        "reasoning": "why you chose this",
        "id": number,
        "action": "click" or "type",
        "text_to_type": "string or null"
    }}
    """
    
    # 2. Modern generate_content call
    response = client.models.generate_content(
        model=MODEL_ID,
        contents=prompt
    )
    
    # 3. Parsing logic
    try:
        # The new SDK is better at returning clean text
        text_output = response.text
        clean_json = text_output.replace("```json", "").replace("```", "").strip()
        return json.loads(clean_json)
    except Exception as e:
        print(f"Error: {e}")
        return None

if __name__ == "__main__":
    test_elements = "ID 2: [A] Gmail\nID 10: [INPUT] Search"
    test_goal = "I want to read my emails"
    print(get_next_action(test_goal, test_elements))