# Smart Meal Planning Assistant

An AI-powered meal planning assistant that helps users plan meals, find recipes using Google Search, and generate organized shopping lists. Built with Google's Agent Development Kit (ADK) using a multi-agent sequential workflow.

## 🎯 Project Overview

**Problem Statement:** Meal planning is a time-consuming weekly task. Users spend hours deciding what to cook, finding recipes, checking ingredients, and creating shopping lists. This repetitive process can be automated with AI agents.

**Solution:** A Smart Meal Planning Assistant that uses a multi-agent system to:
1. Research recipes based on dietary preferences using Google Search
2. Create balanced meal plans for specified time periods
3. Generate organized shopping lists by category
4. Remember user preferences across sessions

**Value Proposition:** This agent saves 2-3 hours per week on meal planning. It remembers dietary restrictions, suggests varied meals, and creates shopping lists automatically.

## 🏗️ Architecture

```
Root Agent (Meal Planning Coordinator)
│
├── Memory Tools:
│   ├── preload_memory (recall past preferences)
│   ├── save_dietary_preference
│   ├── get_dietary_preferences
│   └── save_favorite_recipe / get_favorite_recipes
│
└── Sequential Workflow:
    ├── Step 1: Recipe Research Agent
    │   ├── Tool: Google Search (find recipes)
    │   └── Tool: extract_recipe_info (structure data)
    │   └── Output: recipe_suggestions
    │
    ├── Step 2: Meal Planning Agent
    │   └── Input: recipe_suggestions
    │   └── Output: meal_plan (day-by-day schedule)
    │
    └── Step 3: Shopping List Agent
        ├── Tool: consolidate_ingredients
        ├── Tool: format_shopping_list
        └── Output: shopping_list (organized by category)
```

### Key Concepts Demonstrated

1. **Multi-Agent System (Sequential)**: Recipe Research → Meal Planning → Shopping List
2. **Built-in Tools**: Google Search for recipe discovery
3. **Custom Tools**: Recipe extraction, ingredient consolidation, preference management
4. **Sessions & Memory**: Remembers dietary preferences across conversations
5. **Observability**: LoggingPlugin for debugging and monitoring

## 📋 Requirements

- Python 3.8+
- Google Cloud Project with Gemini API access
- Agent Development Kit (ADK)

## 🚀 Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Google Cloud

Set up your Google Cloud credentials. You can either:

**Option A: Use Service Account (Recommended for production)**
```bash
export GOOGLE_APPLICATION_CREDENTIALS="path/to/your/service-account-key.json"
```

**Option B: Use API Key**
```bash
export GEMINI_API_KEY="your-api-key-here"
```

### 3. Set Environment Variables

Create a `.env` file (or set environment variables):

```bash
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1
```

### 4. Run the Agent (CLI)

```python
from meal_planning_agent.agent import production_runner
from google.genai import types
import asyncio

async def main():
    # Create a session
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
    
    # Run the agent
    async for event in production_runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=query_content
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    print(part.text)

if __name__ == "__main__":
    asyncio.run(main())
```

### 5. Launch the Streamlit Chat UI

Run an interactive UI that lets you chat with the assistant:

```bash
streamlit run meal_planning_agent/streamlit_app.py
```

The app will:

1. Prompt you for a meal planning request.
2. Display conversation history in a chat layout.
3. Show full meal plans and shopping lists in the conversation.

> **Tip:** The Streamlit app automatically loads a `.env` file from the `meal_planning_agent/` directory if present.

## 📖 Usage Examples

### Example 1: First-Time User

```
User: "I need meal ideas for this week. I'm vegetarian and love Italian food."

Agent Flow:
1. Recipe Research Agent → Searches for vegetarian Italian recipes
2. Meal Planning Agent → Creates 7-day meal plan
3. Shopping List Agent → Generates shopping list
4. Root Agent → Presents results, asks to save preferences

Output:
"Here's your vegetarian Italian meal plan for the week:
- Monday: Pasta Primavera
- Tuesday: Margherita Pizza
...

Shopping List:
PRODUCE:
  - bell peppers
  - zucchini
  - tomatoes
  - basil
...

Would you like me to remember that you're vegetarian and prefer Italian cuisine?"
```

### Example 2: Returning User

```
User: "Plan meals for next week"

Agent Flow:
1. preload_memory → Recalls user is vegetarian, prefers Italian
2. Recipe Research Agent → Uses preferences automatically
3. Meal Planning Agent → Creates plan
4. Shopping List Agent → Generates list

Output:
"Based on your preferences (vegetarian, Italian cuisine), here's your meal plan..."
```

## 🗂️ Project Structure

```
meal_planning_agent/
├── agent.py                 # Main agent definitions
├── tools/
│   ├── __init__.py
│   ├── recipe_tools.py      # Recipe extraction & consolidation tools
│   └── memory_tools.py      # Preference management tools
├── requirements.txt         # Dependencies
├── README.md                # This file
└── meal_planning.db         # SQLite database (created automatically)
```

## 🛠️ Technical Details

### Dependencies

- `google-adk` - Agent Development Kit
- `google-genai` - Gemini models

### Model Configuration

- **Model**: `gemini-2.5-flash-lite`
- **Retry Configuration**: 5 attempts with exponential backoff
- **Retry Status Codes**: 429, 500, 503, 504

### Session Storage

- **Service**: `DatabaseSessionService`
- **Database**: SQLite (`meal_planning.db`)
- **Purpose**: Persistent session state across conversations

### Memory Service

- **Service**: `InMemoryMemoryService`
- **Purpose**: Long-term memory for user preferences
- **Upgrade Option**: Can use `VertexAiMemoryBankService` for production

### Observability

- **Plugin**: `LoggingPlugin`
- **Features**: Comprehensive logging for debugging and monitoring

## 🧪 Testing

### Basic Test

```python
from meal_planning_agent.agent import basic_recipe_agent, InMemoryRunner

runner = InMemoryRunner(agent=basic_recipe_agent)
response = await runner.run_debug("Find vegetarian Italian recipes")
print(response)
```

### Full Workflow Test

```python
from meal_planning_agent.agent import root_agent, InMemoryRunner

runner = InMemoryRunner(agent=root_agent)
response = await runner.run_debug("Plan meals for this week. I'm vegetarian.")
print(response)
```

## ✅ Success Criteria

### Minimum Viable Product (MVP):
- ✅ Agent can research recipes using Google Search
- ✅ Agent can create a meal plan from recipes
- ✅ Agent can generate a shopping list
- ✅ Agent remembers dietary preferences

### Enhanced Features:
- ✅ Favorite recipes storage
- ✅ Organized shopping lists by category
- ✅ Memory persistence across sessions
- ✅ Comprehensive logging

## 🔧 Customization

### Adding New Tools

To add custom tools, create functions in `tools/` directory:

```python
from google.adk.tools import FunctionTool

def my_custom_tool(param: str) -> dict:
    """Your custom tool description."""
    return {"status": "success", "result": "..."}

my_tool = FunctionTool(my_custom_tool)
```

Then add to agent tools list in `agent.py`.

### Modifying Agent Instructions

Edit the `instruction` parameter in agent definitions in `agent.py` to change agent behavior.

## 📚 Resources

- [ADK Documentation](https://google.github.io/adk-docs/)
- [Google Cloud Vertex AI](https://cloud.google.com/vertex-ai)
- [Gemini API Documentation](https://ai.google.dev/docs)

## 🤝 Contributing

This is a capstone project for the Google 5-Day AI Agents Course. For questions or improvements, please refer to the course materials and community resources.

## 📝 License

This project is part of the Google 5-Day AI Agents Course capstone project.

## 🎯 Future Enhancements

Potential improvements for production:

1. **Nutrition API Integration**: Add real nutrition calculations
2. **Cost Estimation**: Estimate meal plan costs
3. **Recipe Rating System**: Allow users to rate recipes
4. **Meal Plan Export**: Export to PDF, JSON, or calendar format
5. **Deployment**: Deploy to Vertex AI Agent Engine
6. **A2A Protocol**: Expose recipe agent as a service
7. **Evaluation**: Add test cases for agent evaluation

---

**Built with ❤️ using Google's Agent Development Kit**

