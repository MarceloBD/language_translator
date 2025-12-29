"""Estimate pages use case."""

from ...config import get_settings


def execute(text: str) -> int:
    """
    Estimate number of pages from text length.
    
    Args:
        text: The extracted/translated text
        
    Returns:
        Estimated number of pages (minimum 1)
    """
    settings = get_settings()
    characters = len(text)
    pages = max(1, (characters + settings.characters_per_page - 1) // settings.characters_per_page)
    return pages

