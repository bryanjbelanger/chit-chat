import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    print("Please set GEMINI_API_KEY in .env file")
    sys_exit = True
    import sys
    sys.exit(1)

url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"

while url:
    res = requests.get(url).json()
    for m in res.get("models", []):
        if "generateContent" in m.get("supportedGenerationMethods", []):
            print(m["name"])
    
    token = res.get("nextPageToken")
    if token:
        url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}&pageToken={token}"
    else:
        url = None
