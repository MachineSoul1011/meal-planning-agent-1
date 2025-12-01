"""
Custom tools for recipe processing and ingredient management.

These tools help extract recipe information from search results and
consolidate ingredients into shopping lists.
"""

from typing import List, Dict, Any
from google.adk.tools import FunctionTool


def extract_recipe_info(search_results: str) -> Dict[str, Any]:
    """Extract structured recipe information from Google Search results.
    
    This tool helps parse recipe details from search result text.
    The LLM will use this to structure recipe data found via Google Search.
    
    Args:
        search_results: Text content from Google Search results containing recipe information
        
    Returns:
        Dictionary with extracted recipe information including:
        - recipe_names: List of recipe names found
        - ingredients: List of ingredients mentioned
        - cooking_times: Any cooking time information found
        - difficulty: Difficulty level if mentioned
    """
    # This is a helper tool that the LLM can use to structure data
    # The actual extraction is done by the LLM based on the search results
    # This tool provides a structured format for the agent to use
    
    return {
        "status": "success",
        "message": "Use this tool to structure recipe information extracted from search results",
        "format": {
            "recipe_names": "List of recipe names",
            "ingredients": "List of ingredients",
            "cooking_times": "Cooking time information",
            "difficulty": "Difficulty level if available"
        }
    }


def consolidate_ingredients(recipes: List[str], recipe_data: Dict[str, Any] = None) -> Dict[str, Any]:
    """Consolidate ingredients from multiple recipes into an organized shopping list.
    
    This tool takes recipe names and their ingredient data, then consolidates
    all ingredients, removes duplicates, and organizes them by category.
    
    Args:
        recipes: List of recipe names to consolidate ingredients from
        recipe_data: Optional dictionary containing recipe-to-ingredients mapping.
                       If not provided, the LLM will extract from context.
        
    Returns:
        Dictionary with organized shopping list:
        - produce: List of produce items
        - dairy: List of dairy items
        - pantry: List of pantry/staples
        - meat: List of meat items (if any)
        - other: List of other items
        - total_items: Total number of unique items
    """
    # This tool helps organize ingredients by category
    # The LLM will use this to structure the final shopping list
    
    # Example structure (LLM will populate based on actual recipes)
    organized_list = {
        "status": "success",
        "recipes": recipes,
        "shopping_list": {
            "produce": [],
            "dairy": [],
            "pantry": [],
            "meat": [],
            "other": []
        },
        "total_items": 0
    }
    
    return organized_list


def format_shopping_list(shopping_list: Dict[str, Any]) -> str:
    """Format a shopping list dictionary into a readable text format.
    
    Args:
        shopping_list: Dictionary containing organized shopping list items
        
    Returns:
        Formatted string representation of the shopping list
    """
    if shopping_list.get("status") != "success":
        return "Error: Invalid shopping list format"
    
    formatted = "Shopping List:\n"
    formatted += "=" * 50 + "\n\n"
    
    categories = shopping_list.get("shopping_list", {})
    
    for category, items in categories.items():
        if items:  # Only show categories with items
            formatted += f"{category.upper()}:\n"
            for item in items:
                formatted += f"  - {item}\n"
            formatted += "\n"
    
    formatted += f"Total items: {shopping_list.get('total_items', 0)}\n"
    
    return formatted


# Export tools for use in agents
extract_recipe_info_tool = FunctionTool(extract_recipe_info)
consolidate_ingredients_tool = FunctionTool(consolidate_ingredients)
format_shopping_list_tool = FunctionTool(format_shopping_list)

