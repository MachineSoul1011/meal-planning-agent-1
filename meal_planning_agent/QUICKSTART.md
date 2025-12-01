# Quick Start Guide

## ✅ Code is Complete!

Yes, the code is complete and ready to run. Follow these simple steps:

## 🚀 Step-by-Step Setup

### Step 1: Install Dependencies

Open a terminal in the `meal_planning_agent` directory and run:

```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install google-adk google-genai
```

### Step 2: Get Your Gemini API Key

1. Go to [Google AI Studio](https://aistudio.google.com/app/api-keys)
2. Click "Create API Key"
3. Copy your API key

### Step 3: Set Your API Key

**Option A: Environment Variable (Recommended)**

**Windows (PowerShell):**
```powershell
$env:GOOGLE_API_KEY="your-api-key-here"
```

**Windows (Command Prompt):**
```cmd
set GOOGLE_API_KEY=your-api-key-here
```

**Linux/Mac:**
```bash
export GOOGLE_API_KEY="your-api-key-here"
```

**Option B: Create a .env File**

Create a file named `.env` in the `meal_planning_agent` directory:

```
GOOGLE_API_KEY=your-api-key-here
```

Then install python-dotenv:
```bash
pip install python-dotenv
```

### Step 4: Run the Agent

**Simple Way (Recommended):**

```bash
python run_example.py
```

**Or use Python directly:**

```python
import asyncio
import os
from agent import production_runner
from google.genai import types

# Set your API key
os.environ["GOOGLE_API_KEY"] = "your-api-key-here"

async def main():
    user_id = "user_123"
    session_id = "session_001"
    
    # Create session
    await production_runner._session_service.create_session(
        app_name="meal_planning_app",
        user_id=user_id,
        session_id=session_id
    )
    
    # Query the agent
    query = "Plan meals for this week. I'm vegetarian and love Italian food."
    query_content = types.Content(role="user", parts=[types.Part(text=query)])
    
    # Run
    async for event in production_runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=query_content
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    print(part.text, end="", flush=True)

asyncio.run(main())
```

### Step 5: Launch the Streamlit Chat UI

Prefer a visual interface? Run:

```bash
streamlit run meal_planning_agent/streamlit_app.py
```

The UI provides a chat experience to enter meal planning requests and view the agent's responses.

## 📝 Example Queries

Try these queries:

1. **Basic meal planning:**
   ```
   "Plan meals for this week. I'm vegetarian."
   ```

2. **With cuisine preference:**
   ```
   "Plan meals for next week. I love Italian food and I'm vegetarian."
   ```

3. **Specific dietary needs:**
   ```
   "Create a meal plan for 7 days. I'm vegan and gluten-free."
   ```

4. **Quick recipes:**
   ```
   "Find quick dinner recipes for this week. I'm vegetarian."
   ```

## 🔍 Troubleshooting

### Error: "GOOGLE_API_KEY not found"
- Make sure you set the environment variable or created the .env file
- Restart your terminal after setting environment variables

### Error: "Module not found: google.adk"
- Run: `pip install google-adk`

### Error: "429 Too Many Requests"
- You're hitting rate limits. Wait a few minutes and try again.

### Error: "Permission denied" or authentication errors
- Verify your API key is correct
- Make sure the API key has access to Gemini API

## 📁 Project Structure

```
meal_planning_agent/
├── agent.py              # Main agent code
├── run_example.py        # Simple run script (USE THIS!)
├── tools/
│   ├── recipe_tools.py   # Recipe processing tools
│   └── memory_tools.py    # Memory management tools
├── requirements.txt      # Dependencies
├── README.md            # Full documentation
└── QUICKSTART.md        # This file
```

## 🎯 What Happens When You Run It?

1. **Recipe Research Agent** searches Google for recipes matching your preferences
2. **Meal Planning Agent** creates a balanced meal plan
3. **Shopping List Agent** generates an organized shopping list
4. The agent remembers your preferences for next time!

## 💡 Tips

- The first run might take longer as it searches for recipes
- The agent will save your preferences automatically
- Check `meal_planning.db` for stored session data
- Use `run_example.py` for the easiest way to test

## 🆘 Need Help?

- Check the full [README.md](README.md) for detailed documentation
- Review the code comments in `agent.py`
- Make sure your API key is valid and has proper permissions

---

**Ready to go! Just set your API key and run `python run_example.py`** 🚀

