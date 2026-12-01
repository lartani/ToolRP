from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from pathlib import Path
from services.packs import get_all_packs, create_resource_pack, export_pack, get_pack
from core.config import Version, EXPORTED_PACKS_DIR
from enum import Enum

router = APIRouter(
    prefix="/packs",
    tags=["packs"],)

@router.get("/")
def get_packs():
    packs = get_all_packs()
    if packs is None:
        return HTTPException(status_code=404, detail="No resource packs found.")
    return [pack.name for pack in packs]

@router.post("/create")
def create_pack(name: str, version: Version | None = None): # type: ignore
    if not name:
        raise HTTPException(status_code=400, detail="Resource pack name cannot be empty.")
    if version is None:
        version = Version["VERSION_0"]
    pack_dir = create_resource_pack(name, version)
    return {"message": f"Resource pack '{name}' created successfully.", "path": str(pack_dir)}

@router.get("/{name}")
def get_exported_pack(name: str):
    background_tasks = BackgroundTasks()
    try:
        pack = get_pack(name)
        path = Path(export_pack(pack, False))
        background_tasks.add_task(path.unlink, missing_ok=True)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Resource pack '{name}' does not exist.")
    return FileResponse(path=path, filename=f"{name}.zip", media_type="application/zip", background = background_tasks)