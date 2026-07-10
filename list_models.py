import os
import requests
import sys

from dotenv import load_dotenv

load_dotenv()

if not (api_key := os.environ.get("GEMINI_API_KEY")):
    print("Please set GEMINI_API_KEY in .env file")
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
