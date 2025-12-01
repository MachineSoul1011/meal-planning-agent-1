"""
Memory tools for managing user preferences and dietary restrictions.

These tools allow the agent to save and retrieve user preferences
across sessions using session state and memory services.
"""

from typing import Dict, Any, Optional
from google.adk.tools import FunctionTool
from google.adk.tools.tool_context import ToolContext


def save_dietary_preference(
    tool_context: ToolContext,
    preference_type: str,
    value: str
) -> Dict[str, Any]:
    """Save a dietary preference to session state and memory.
    
    This tool stores user preferences like dietary restrictions, cuisine preferences,
    and other meal planning preferences for future use.
    
    Args:
        tool_context: Tool context providing access to session state
        preference_type: Type of preference (e.g., "dietary_restriction", "cuisine", "allergies")
        value: The preference value (e.g., "vegetarian", "Italian", "no nuts")
        
    Returns:
        Dictionary with status and confirmation message
    """
    try:
        # Save to session state with a consistent prefix
        key = f"preference:{preference_type}"
        tool_context.state[key] = value
        
        return {
            "status": "success",
            "message": f"Saved {preference_type}: {value}",
            "preference_type": preference_type,
            "value": value
        }
    except Exception as e:
        return {
            "status": "error",
            "error_message": f"Failed to save preference: {str(e)}"
        }


def get_dietary_preferences(tool_context: ToolContext) -> Dict[str, Any]:
    """Retrieve all dietary preferences from session state.
    
    Args:
        tool_context: Tool context providing access to session state
        
    Returns:
        Dictionary with status and all saved preferences
    """
    try:
        preferences = {}
        
        # Extract all preferences from session state
        for key, value in tool_context.state.items():
            if key.startswith("preference:"):
                pref_type = key.replace("preference:", "")
                preferences[pref_type] = value
        
        return {
            "status": "success",
            "preferences": preferences,
            "count": len(preferences)
        }
    except Exception as e:
        return {
            "status": "error",
            "error_message": f"Failed to retrieve preferences: {str(e)}"
        }


def save_favorite_recipe(
    tool_context: ToolContext,
    recipe_name: str,
    cuisine: Optional[str] = None,
    meal_type: Optional[str] = None
) -> Dict[str, Any]:
    """Save a favorite recipe to session state.
    
    Args:
        tool_context: Tool context providing access to session state
        recipe_name: Name of the recipe
        cuisine: Optional cuisine type
        meal_type: Optional meal type (breakfast, lunch, dinner)
        
    Returns:
        Dictionary with status and confirmation
    """
    try:
        # Store favorite recipes in a list format
        favorites_key = "favorites:recipes"
        if favorites_key not in tool_context.state:
            tool_context.state[favorites_key] = []
        
        recipe_data = {
            "name": recipe_name,
            "cuisine": cuisine,
            "meal_type": meal_type
        }
        
        # Add to favorites if not already present
        favorites = tool_context.state[favorites_key]
        if recipe_data not in favorites:
            favorites.append(recipe_data)
            tool_context.state[favorites_key] = favorites
        
        return {
            "status": "success",
            "message": f"Saved favorite recipe: {recipe_name}",
            "recipe": recipe_data
        }
    except Exception as e:
        return {
            "status": "error",
            "error_message": f"Failed to save favorite recipe: {str(e)}"
        }


def get_favorite_recipes(tool_context: ToolContext) -> Dict[str, Any]:
    """Retrieve all favorite recipes from session state.
    
    Args:
        tool_context: Tool context providing access to session state
        
    Returns:
        Dictionary with status and list of favorite recipes
    """
    try:
        favorites_key = "favorites:recipes"
        favorites = tool_context.state.get(favorites_key, [])
        
        return {
            "status": "success",
            "favorites": favorites,
            "count": len(favorites)
        }
    except Exception as e:
        return {
            "status": "error",
            "error_message": f"Failed to retrieve favorite recipes: {str(e)}"
        }


# Export tools for use in agents
save_dietary_preference_tool = FunctionTool(save_dietary_preference)
get_dietary_preferences_tool = FunctionTool(get_dietary_preferences)
save_favorite_recipe_tool = FunctionTool(save_favorite_recipe)
get_favorite_recipes_tool = FunctionTool(get_favorite_recipes)

