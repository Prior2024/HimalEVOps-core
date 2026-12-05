import os
from dotenv import load_dotenv
from pathlib import Path

env_path = Path(__file__).resolve().parent / ".env"
print(f"Looking for file at: {env_path}")
print(f"Does file exist? {env_path.exists()}")

if env_path.exists():
    with open(env_path, 'r') as f:
        print("File contents:")
        print(f.read())

load_dotenv(dotenv_path=env_path)
print(f"DATABASE_URL loaded: {os.getenv('DATABASE_URL')}")