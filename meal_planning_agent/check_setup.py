"""
Helper script to check if your .env file is set up correctly.
"""

import os
from pathlib import Path

# Get the directory where this script is located
script_dir = Path(__file__).parent
env_file = script_dir / ".env"

print("=" * 70)
print("Checking .env Setup")
print("=" * 70)
print()

# Check if .env file exists
if env_file.exists():
    print(f"[OK] Found .env file at: {env_file}")
    print()
    
    # Try to read it
    try:
        with open(env_file, 'r') as f:
            content = f.read().strip()
            print(".env file contents:")
            print("-" * 70)
            # Mask the API key for security
            if "GOOGLE_API_KEY" in content:
                lines = content.split('\n')
                for line in lines:
                    if line.startswith("GOOGLE_API_KEY"):
                        # Show masked version
                        if "=" in line:
                            key_part = line.split("=", 1)[1].strip()
                            if key_part:
                                masked = key_part[:10] + "..." + key_part[-4:] if len(key_part) > 14 else "***"
                                print(f"GOOGLE_API_KEY={masked}")
                            else:
                                print(line + " (empty value)")
                        else:
                            print(line)
                    else:
                        print(line)
            else:
                print(content)
            print("-" * 70)
    except Exception as e:
        print(f"[ERROR] Error reading .env file: {e}")
else:
    print(f"[ERROR] .env file NOT found at: {env_file}")
    print()
    print("To create it, run this command in the terminal:")
    print(f'  echo GOOGLE_API_KEY=your-api-key-here > "{env_file}"')
    print()
    print("Or create it manually with this content:")
    print("  GOOGLE_API_KEY=your-api-key-here")

print()

# Check if python-dotenv is installed
try:
    import dotenv
    print("[OK] python-dotenv is installed")
except ImportError:
    print("[ERROR] python-dotenv is NOT installed")
    print("   Install it with: pip install python-dotenv")

print()

# Try to load and check environment variable
try:
    from dotenv import load_dotenv
    load_dotenv(dotenv_path=env_file if env_file.exists() else None)
    api_key = os.environ.get("GOOGLE_API_KEY")
    
    if api_key:
        masked = api_key[:10] + "..." + api_key[-4:] if len(api_key) > 14 else "***"
        print(f"[OK] GOOGLE_API_KEY loaded successfully! (Key: {masked})")
        print(f"   Key length: {len(api_key)} characters")
    else:
        print("[ERROR] GOOGLE_API_KEY not found in environment after loading .env")
        print("   Check that your .env file contains: GOOGLE_API_KEY=your-key")
except ImportError:
    print("[WARNING] Cannot test loading (python-dotenv not installed)")
except Exception as e:
    print(f"[ERROR] Error loading .env: {e}")

print()
print("=" * 70)

