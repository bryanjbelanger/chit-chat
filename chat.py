import os
import sys
import subprocess
from dotenv import load_dotenv

load_dotenv()

try:
    from google import genai
    from google.genai import types
except ImportError:
    print("Please install google-genai: poetry add google-genai")
    sys.exit(1)

api_key = os.environ.get("GEMINI_API_KEY")

if not api_key:
    print("Warning: GEMINI_API_KEY environment variable is not set.")
    print("Please export your API key to GEMINI_API_KEY.")
    sys.exit(1)

if "GOOGLE_API_KEY" in os.environ:
    del os.environ["GOOGLE_API_KEY"]

api_key = api_key.strip()

def list_files(directory: str) -> str:
    """Lists files in the specified directory. Use '.' for the current project directory."""
    try:
        return subprocess.check_output(["ls", "-la", directory], text=True)
    except Exception as e:
        return f"Error listing files: {e}"

def read_file(filepath: str) -> str:
    """Reads the contents of a specific file."""
    try:
        with open(filepath, 'r') as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {e}"

try:
    base_url = os.environ.get("GEMINI_BASE_URL")
    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(base_url=base_url) if base_url else None
    )
    agent_id = "agents/antigravity-preview-05-2026"
    
    print(f"\nTalking to the Antigravity 2.0 LLM via Interactions API (Agent: {agent_id})... (type 'quit' to exit)")
    print("-" * 50)
    
    interaction_id = None
    
    while True:
        user_input = input("You: ")
        if user_input.lower() in ['quit', 'exit']:
            break
        
        if not user_input.strip():
            continue

        try:
            interaction = client.interactions.create(
                agent=agent_id,
                environment={'type': 'remote'},
                input=user_input,
                previous_interaction_id=interaction_id
            )
            
            # Save the ID for the next turn to maintain conversation history
            interaction_id = interaction.id
            
            print(f"\nAgent: {interaction.output_text}\n")
        except Exception as e:
            print(f"\nAn error occurred while sending message: {e}\n")

except Exception as e:
    print(f"\nFailed to initialize the Google GenAI client: {e}")
