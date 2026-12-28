"""TYEBARA — Google Drive router."""
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import Response
from typing import Optional
from ..services import google_drive_service as gds

router = APIRouter(prefix="/api/drive", tags=["Google Drive"])


@router.get("/auth-url")
async def get_auth_url():
    return {"url": gds.get_auth_url()}


@router.get("/callback")
async def oauth_callback(code: str):
    try:
        tokens = await gds.exchange_code(code)
        return {"status": "connected", "token_type": tokens.get("token_type")}
    except Exception as e:
        raise HTTPException(400, str(e))


@router.get("/status")
async def drive_status():
    return await gds.sync_status()


@router.get("/files")
async def list_files(folder_id: Optional[str] = None, mime: str = ""):
    return await gds.list_files(folder_id=folder_id, mime_filter=mime)


@router.get("/download/{file_id}")
async def download_file(file_id: str, name: str = "file"):
    try:
        content = await gds.download_file(file_id)
        return Response(
            content=content,
            headers={"Content-Disposition": f'attachment; filename="{name}"'},
            media_type="application/octet-stream",
        )
    except Exception as e:
        raise HTTPException(400, str(e))


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    folder_id: Optional[str] = Form(None),
):
    content = await file.read()
    result = await gds.upload_file(
        name=file.filename or "upload",
        content=content,
        mime=file.content_type or "application/octet-stream",
        folder_id=folder_id,
    )
    return result


@router.post("/sync/entreprises")
async def sync_entreprises(data: dict):
    folder_id = await gds.get_or_create_folder(gds.TYEBARA_FOLDER_NAME)
    result = await gds.upload_json_database("entreprises.json", data, folder_id)
    return {"synced": True, "file": result}


@router.post("/sync/demandeurs")
async def sync_demandeurs(data: dict):
    folder_id = await gds.get_or_create_folder(gds.TYEBARA_FOLDER_NAME)
    result = await gds.upload_json_database("demandeurs.json", data, folder_id)
    return {"synced": True, "file": result}


@router.post("/sync/cvs")
async def sync_cvs(data: dict):
    folder_id = await gds.get_or_create_folder(gds.TYEBARA_FOLDER_NAME)
    result = await gds.upload_json_database("cvs.json", data, folder_id)
    return {"synced": True, "file": result}
