"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Pattern matches staff IDs: E followed by exactly 3 digits, with word boundaries
    pattern = r'\bE\d{3}\b'
    
    # Find all staff IDs in the text (case-insensitive)
    matches = re.findall(pattern, text, re.IGNORECASE)
    
    # Normalize to uppercase for comparison
    asker_id_upper = asker_id.upper()
    
    # Check if any matched ID is different from the asker's ID
    for match in matches:
        if match.upper() != asker_id_upper:
            return {
                "title": "Access restricted",
                "reason": "You can only view your own expense claims and information."
            }
    
    # No other employee IDs found, or only the asker's own ID
    return None
