from fastapi import APIRouter

from app.core.config import settings

router = APIRouter(prefix="/system", tags=["System & Supabase Alignment"])


@router.get("/supabase-status")
def get_supabase_alignment_status():
    """
    Report safe non-secret Supabase alignment metadata for project ridgevvxlgtequajttjx.
    Never exposes private/service_role keys.
    """
    configured = bool(settings.supabase_url and settings.supabase_publishable_key)
    return {
        "projectRef": "ridgevvxlgtequajttjx",
        "configured": configured,
        "supabaseUrl": settings.supabase_url or "https://ridgevvxlgtequajttjx.supabase.co",
        "databaseEngine": "postgresql" if "postgres" in settings.database_url else "sqlite",
        "alignedSchemas": ["economy", "ingestion", "market", "ml", "platform", "quality"],
        "catalogSources": [
            "CBOS",
            "WORLD_BANK_RTFX",
            "WORLD_BANK_PINK_SHEET",
            "DUKASCOPY",
            "BINANCE_P2P",
            "SUDAEXCH",
            "OTHER_SOURCE",
        ],
    }
