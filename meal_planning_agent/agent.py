"""
Smart Meal Planning Assistant

A multi-agent system that helps users plan meals, find recipes using Google Search,
and generate shopping lists. This implementation uses Google Search only (no external databases).

Architecture:
- Root Agent (Meal Planning Coordinator)
  - Sequential Workflow:
    1. Recipe Research Agent (Google Search)
    2. Meal Planning Agent (LLM-based planning)
    3. Shopping List Agent (Ingredient consolidation)
  - Memory: Dietary preferences, favorite recipes
"""

from google.adk.agents import LlmAgent, SequentialAgent
from google.adk.models.google_llm import Gemini
from google.adk.runners import InMemoryRunner, Runner
from google.adk.tools import google_search, load_memory
from google.adk.sessions import DatabaseSessionService, InMemorySessionService
from google.adk.memory import InMemoryMemoryService
from google.adk.plugins.logging_plugin import LoggingPlugin
from google.genai import types
# Import custom tools
# Use relative imports for package structure
try:
    from .tools.recipe_tools import (
        extract_recipe_info_tool,
        consolidate_ingredients_tool,
        format_shopping_list_tool
    )
    from .tools.memory_tools import (
        save_dietary_preference_tool,
        get_dietary_preferences_tool,
        save_favorite_recipe_tool,
        get_favorite_recipes_tool
    )
except ImportError:
    # Fallback for direct execution
    from tools.recipe_tools import (
        extract_recipe_info_tool,
        consolidate_ingredients_tool,
        format_shopping_list_tool
    )
    from tools.memory_tools import (
        save_dietary_preference_tool,
        get_dietary_preferences_tool,
        save_favorite_recipe_tool,
        get_favorite_recipes_tool
    )

# Configure retry options for API calls
retry_config = types.HttpRetryOptions(
    attempts=5,
    exp_base=7,
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504]
)

# Phase 1: Basic Agent with Google Search (kept for reference/testing)
basic_recipe_agent = LlmAgent(
    name="BasicRecipeAgent",
    model=Gemini(model="gemini-2.5-flash-lite", retry_options=retry_config),
    description="A simple agent that searches for recipes using Google Search",
    instruction="""You are a helpful meal planning assistant.
    
    When users ask for recipes or meal ideas:
    1. Use google_search to find relevant recipes based on their preferences
    2. Extract recipe names, key ingredients, and cooking information from search results
    3. Present the recipes in a clear, organized format
    4. Consider dietary restrictions (vegetarian, vegan, gluten-free, etc.) if mentioned
    
    Be friendly and provide practical meal suggestions.""",
    tools=[google_search],
)

# Phase 2: Multi-Agent Sequential Workflow

# Agent 1: Recipe Research Agent
# Searches for recipes using Google Search and extracts recipe information
recipe_research_agent = LlmAgent(
    name="RecipeResearchAgent",
    model=Gemini(model="gemini-2.5-flash-lite", retry_options=retry_config),
    description="Specialized agent for finding recipes using Google Search",
    instruction="""You are a recipe research specialist.

    Your task is to find recipes based on user preferences:
    1. Use google_search to find recipes matching the user's dietary preferences, cuisine preferences, and meal type
    2. Extract recipe information from search results including:
       - Recipe names (5-7 recipes)
       - Key ingredients for each recipe
       - Cooking time if available
       - Brief description of each recipe
    3. Use extract_recipe_info tool to structure the recipe data
    4. Consider dietary restrictions (vegetarian, vegan, gluten-free, allergies, etc.)
    5. Consider cuisine preferences (Italian, Mexican, Asian, etc.)
    6. Consider meal type (breakfast, lunch, dinner, snacks)
    
    Return a structured list of 5-7 recipe suggestions with their key details.
    Format your output clearly with recipe names, ingredients, and brief descriptions.""",
    tools=[google_search],
    output_key="recipe_suggestions",
)

# Agent 2: Meal Planning Agent
# Takes recipe suggestions and creates a balanced meal plan
meal_planning_agent = LlmAgent(
    name="MealPlanningAgent",
    model=Gemini(model="gemini-2.5-flash-lite", retry_options=retry_config),
    description="Specialized agent for creating balanced meal plans",
    instruction="""You are a meal planning specialist.

    Your task is to create a balanced meal plan from recipe suggestions:
    1. Review the recipe suggestions: {recipe_suggestions}
    2. Create a meal plan for the requested time period (e.g., 7 days, 1 week)
    3. Ensure variety - don't repeat the same recipe too frequently
    4. Balance meals across different meal types (breakfast, lunch, dinner)
    5. Consider nutritional balance (mix of proteins, vegetables, grains)
    6. Consider cooking time and complexity for practical meal planning
    7. Organize the meal plan by day and meal type
    
    Output a structured meal plan with:
    - Day of the week
    - Meal type (breakfast, lunch, dinner, snack)
    - Recipe name
    - Brief note about the meal
    
    Format your output as a clear, day-by-day meal plan.""",
    tools=[],
    output_key="meal_plan",
)

# Agent 3: Shopping List Agent
# Extracts ingredients from meal plan and creates organized shopping list
shopping_list_agent = LlmAgent(
    name="ShoppingListAgent",
    model=Gemini(model="gemini-2.5-flash-lite", retry_options=retry_config),
    description="Specialized agent for generating organized shopping lists",
    instruction="""You are a shopping list organizer.

    Your task is to create a consolidated shopping list from a meal plan:
    1. Extract all recipes from the meal plan: {meal_plan}
    2. Identify all ingredients needed for all recipes in the meal plan
    3. Organize ingredients by category:
       - Produce (fruits, vegetables)
       - Dairy (milk, cheese, yogurt)
       - Pantry (grains, spices, oils, canned goods)
       - Meat (if applicable)
       - Other (items that don't fit other categories)
    4. Remove duplicates and consolidate similar items
    5. Format the shopping list in a clean, readable format
    
    Provide a clean, organized shopping list grouped by category.
    Make it easy to use at the grocery store.""",
    tools=[],
    output_key="shopping_list",
)

# Sequential Workflow: Recipe Research → Meal Planning → Shopping List
meal_planning_workflow = SequentialAgent(
    name="MealPlanningWorkflow",
    sub_agents=[recipe_research_agent, meal_planning_agent, shopping_list_agent],
)

# Phase 3: Memory & Sessions Integration

# Root Coordinator Agent with Memory
# Orchestrates the meal planning workflow and interacts with users
# Now includes memory tools to remember preferences across sessions
root_agent = LlmAgent(
    name="MealPlanningCoordinator",
    model=Gemini(model="gemini-2.5-flash-lite", retry_options=retry_config),
    description="Main coordinator agent for meal planning assistance with memory",
    instruction="""You are a helpful meal planning assistant with memory capabilities.

    When users ask for meal planning help:
    1. Use load_memory to recall their past preferences (dietary restrictions, cuisine preferences, etc.) if needed
    2. Use get_dietary_preferences to retrieve saved preferences from the current session
    3. Understand their current request:
       - Dietary restrictions (vegetarian, vegan, allergies, etc.)
       - Cuisine preferences (Italian, Mexican, Asian, etc.)
       - Time period (e.g., "this week", "7 days", "next week")
       - Meal types they want (breakfast, lunch, dinner, all)
    4. If preferences are mentioned, use save_dietary_preference to save them for future use
    5. Automatically use your sub-agents to create a complete meal plan:
       - The workflow will research recipes, create a meal plan, and generate a shopping list
       - You don't need to call it explicitly - it will run automatically
    6. Present the results in a friendly, organized way:
       - Show the meal plan day by day
       - Show the organized shopping list
    7. If the user likes a recipe, offer to save it using save_favorite_recipe
    8. Ask if they want to save their preferences for future use
    
    Be conversational, helpful, and provide practical meal planning advice.
    Remember user preferences from past conversations and use them automatically.
    If the user doesn't specify preferences, use saved preferences or ask clarifying questions.
    
    IMPORTANT: When the user asks for meal planning, your sub-agents will automatically handle:
    - Recipe research (finds recipes using Google Search)
    - Meal planning (creates balanced meal schedule)
    - Shopping list generation (organizes ingredients)
    You just need to present the final results to the user.""",
    tools=[
        load_memory,
        save_dietary_preference_tool,
        get_dietary_preferences_tool,
        save_favorite_recipe_tool,
        get_favorite_recipes_tool
    ],
    sub_agents=[meal_planning_workflow],
)

# Session and Memory Services Setup
# DatabaseSessionService for persistent sessions (uses SQLite)
# Export session_service so it can be used in run_example.py
#session_service = DatabaseSessionService(db_url="sqlite:///meal_planning.db")
session_service = DatabaseSessionService(db_url="sqlite+aiosqlite:///meal_planning.db")
# InMemoryMemoryService for long-term memory (can upgrade to VertexAiMemoryBankService for production)
memory_service = InMemoryMemoryService()

# Phase 4: Observability & Production Setup

# Production Runner with Session, Memory, and Observability
# This runner supports persistent sessions, memory across conversations, and logging
# Note: LoggingPlugin removed for Windows compatibility (emojis cause encoding issues)
# Uncomment the plugins line below if you're on Linux/Mac or want to handle encoding
production_runner = Runner(
    agent=root_agent,
    app_name="meal_planning_app",
    session_service=session_service,
    memory_service=memory_service,
    # plugins=[LoggingPlugin()],  # Uncomment for observability (may cause issues on Windows)
)

# For testing
if __name__ == "__main__":
    # Test the sequential workflow
    runner = InMemoryRunner(agent=root_agent)
    
    # Example query
    test_query = "Plan meals for this week. I'm vegetarian and love Italian food."
    print(f"Testing with query: {test_query}\n")
    
    # Note: This requires async execution in a real environment
    # import asyncio
    # response = asyncio.run(runner.run_debug(test_query))
    # print(response)

