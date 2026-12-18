"""GET /api/lawyers/nearby - cyber-crime lawyers in the city of the caller's coordinates (scraped, cached)."""
import requests
from fastapi import APIRouter, Depends, HTTPException, Query

from ..auth import get_current_user
from ..lawyer_scraper import find_lawyers
from ..models import User

router = APIRouter(prefix="/api", tags=["Lawyer Finder"])


@router.get("/lawyers/nearby")
def nearby(lat: float = Query(..., ge=-90, le=90), lon: float = Query(..., ge=-180, le=180),
           limit: int = Query(6, ge=1, le=10), _user: User = Depends(get_current_user)):
    # Registered users only: get_current_user answers 401 without a valid sign-in token.
    try:
        return find_lawyers(lat, lon, limit)
    except LookupError as e:
        raise HTTPException(404, str(e))
    except requests.RequestException:
        raise HTTPException(502, "The lawyer directory could not be reached. Please try again shortly.")
