"""
Simple example script to run the Meal Planning Assistant.

Before running:
1. Set your Gemini API key as an environment variable:
   - Windows: set GOOGLE_API_KEY=your-api-key-here
   - Linux/Mac: export GOOGLE_API_KEY=your-api-key-here
   
2. Or create a .env file in the meal_planning_agent directory with:
   GOOGLE_API_KEY=your-api-key-here

Get your API key from: https://aistudio.google.com/app/api-keys
"""

import os
import asyncio
from pathlib import Path
from google.genai import types

# Get the directory where this script is located
script_dir = Path(__file__).parent

# Try to load from .env file if python-dotenv is installed
try:
    from dotenv import load_dotenv
    # Load .env file from the same directory as this script
    env_path = script_dir / ".env"
    if env_path.exists():
        load_dotenv(dotenv_path=env_path)
        print(f"[OK] Loading .env file from: {env_path}")
    else:
        # Try current directory as fallback
        load_dotenv()
        print("[OK] Attempting to load .env from current directory")
except ImportError:
    print("[WARNING] python-dotenv not installed. Install with: pip install python-dotenv")
    print("   Or set GOOGLE_API_KEY as environment variable instead.")
except Exception as e:
    print(f"[WARNING] Error loading .env file: {e}")

# Import the agent and session service
from agent import root_agent, production_runner, session_service


async def run_meal_planning_example():
    """Example of running the meal planning assistant."""
    
    # Check if API key is set
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        print("❌ Error: GOOGLE_API_KEY not found!")
        print(f"\nLooking for .env file in: {script_dir}")
        env_file = script_dir / ".env"
        if env_file.exists():
            print(f"   Found .env file at: {env_file}")
            print("   But API key not loaded. Check .env file format:")
            print("   It should contain: GOOGLE_API_KEY=your-key-here")
        else:
            print(f"   .env file not found at: {env_file}")
        print("\nPlease set your Gemini API key:")
        print("  Windows: set GOOGLE_API_KEY=your-api-key-here")
        print("  Linux/Mac: export GOOGLE_API_KEY=your-api-key-here")
        print(f"\nOr create a .env file at: {env_file}")
        print("   With content: GOOGLE_API_KEY=your-api-key-here")
        print("\nGet your API key from: https://aistudio.google.com/app/api-keys")
        return
    
    # Mask the API key for security (show only first and last few chars)
    masked_key = api_key[:10] + "..." + api_key[-4:] if len(api_key) > 14 else "***"
    print(f"[OK] API key found! (Key: {masked_key})")
    print("\n[STARTING] Meal Planning Assistant...\n")
    
    # Create a session with unique ID
    import uuid
    user_id = "demo_user"
    session_id = f"demo_session_{uuid.uuid4().hex[:8]}"
    
    try:
        # Create session using the session_service directly
        await session_service.create_session(
            app_name="meal_planning_app",
            user_id=user_id,
            session_id=session_id
        )
        print(f"[OK] Session created: {session_id}\n")
        
        # Example query
        query = "Plan meals for this week. I'm vegetarian and love Italian food."
        print(f"User Query: {query}\n")
        print("Agent Response:\n")
        print("=" * 70)
        
        # Create query content
        query_content = types.Content(role="user", parts=[types.Part(text=query)])
        
        # Run the agent and stream responses
        async for event in production_runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=query_content
        ):
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        print(part.text, end="", flush=True)
        
        print("\n" + "=" * 70)
        print("\n[SUCCESS] Meal planning complete!")
        
    except Exception as e:
        print(f"\n[ERROR] Error: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Make sure your API key is valid")
        print("2. Check that you have internet connection (for Google Search)")
        print("3. Verify google-adk is installed: pip install google-adk")


async def run_simple_test():
    """Simple test with InMemoryRunner (no session persistence)."""
    from agent import basic_recipe_agent
    from google.adk.runners import InMemoryRunner
    
    print("[TEST] Running simple test with basic agent...\n")
    
    runner = InMemoryRunner(agent=basic_recipe_agent)
    query = "Find vegetarian Italian recipes for dinner"
    
    print(f"Query: {query}\n")
    print("Response:\n")
    
    try:
        response = await runner.run_debug(query)
        print(response)
    except Exception as e:
        print(f"Error: {str(e)}")


if __name__ == "__main__":
    print("=" * 70)
    print("Smart Meal Planning Assistant")
    print("=" * 70)
    print()
    
    # Run the full example
    asyncio.run(run_meal_planning_example())
    
    # Uncomment to run simple test instead:
    # asyncio.run(run_simple_test())

