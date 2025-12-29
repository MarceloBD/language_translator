"""
Languages routes for supported translation languages.

Provides endpoint to get list of supported languages.
"""

from fastapi import APIRouter

from ..models import LanguagesResponse
from ..performance import get_cached_languages

router = APIRouter(
    prefix="/api",
    tags=["Languages"]
)


@router.get("/languages", response_model=LanguagesResponse)
async def get_languages():
    """
    Get list of supported languages for translation.
    
    **Public endpoint** - No authentication required.
    
    Returns a list of language codes with their names.
    Languages are cached for optimal performance.
    """
    return LanguagesResponse(languages=get_cached_languages())


