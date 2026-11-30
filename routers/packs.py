from fastapi import APIRouter, HTTPException
from ToolRP.services.packs import get_all_packs

router = APIRouter(
    prefix="/packs",
    tags=["packs"],)

@router.get("/")
def get_packs():
    packs = get_all_packs()
    if packs is None:
        return HTTPException(status_code=404, detail="No resource packs found.")
    return [pack.name for pack in packs]