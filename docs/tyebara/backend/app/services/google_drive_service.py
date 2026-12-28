"""TYEBARA — Google Drive integration service."""
import os
import io
import json
import httpx
from typing import Optional, List, Dict, Any
from pathlib import Path

GOOGLE_CLIENT_ID     = os.getenv("GOOGLE_CLIENT_ID", "")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET", "")
GOOGLE_REDIRECT_URI  = os.getenv("GOOGLE_REDIRECT_URI", "http://localhost:8000/api/drive/callback")

DRIVE_SCOPES = [
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/drive.metadata.readonly",
]

TYEBARA_FOLDER_NAME = "TYEBARA_Data"

# Stored token (in-memory for demo; persist to SQLite in production)
_token_store: Dict[str, Any] = {}


def get_auth_url() -> str:
    scope = " ".join(DRIVE_SCOPES)
    return (
        "https://accounts.google.com/o/oauth2/v2/auth"
        f"?client_id={GOOGLE_CLIENT_ID}"
        f"&redirect_uri={GOOGLE_REDIRECT_URI}"
        "&response_type=code"
        f"&scope={scope}"
        "&access_type=offline"
        "&prompt=consent"
    )


async def exchange_code(code: str) -> Dict:
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.post("https://oauth2.googleapis.com/token", data={
            "code": code,
            "client_id": GOOGLE_CLIENT_ID,
            "client_secret": GOOGLE_CLIENT_SECRET,
            "redirect_uri": GOOGLE_REDIRECT_URI,
            "grant_type": "authorization_code",
        })
        r.raise_for_status()
        tokens = r.json()
        _token_store.update(tokens)
        return tokens


async def refresh_token() -> str:
    if not _token_store.get("refresh_token"):
        raise RuntimeError("Pas de refresh_token. Reconnectez Google Drive.")
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.post("https://oauth2.googleapis.com/token", data={
            "refresh_token": _token_store["refresh_token"],
            "client_id": GOOGLE_CLIENT_ID,
            "client_secret": GOOGLE_CLIENT_SECRET,
            "grant_type": "refresh_token",
        })
        r.raise_for_status()
        data = r.json()
        _token_store["access_token"] = data["access_token"]
        return data["access_token"]


async def _access_token() -> str:
    token = _token_store.get("access_token", "")
    if not token:
        raise RuntimeError("Google Drive non connecté. Utilisez /api/drive/auth.")
    return token


async def _auth_headers() -> Dict:
    token = await _access_token()
    return {"Authorization": f"Bearer {token}"}


async def list_files(folder_id: Optional[str] = None, mime_filter: str = "") -> List[Dict]:
    headers = await _auth_headers()
    q_parts = ["trashed = false"]
    if folder_id:
        q_parts.append(f"'{folder_id}' in parents")
    if mime_filter:
        q_parts.append(f"mimeType = '{mime_filter}'")
    q = " and ".join(q_parts)
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.get(
            "https://www.googleapis.com/drive/v3/files",
            headers=headers,
            params={"q": q, "fields": "files(id,name,mimeType,size,modifiedTime,webViewLink)"},
        )
        r.raise_for_status()
        return r.json().get("files", [])


async def get_or_create_folder(name: str, parent_id: Optional[str] = None) -> str:
    headers = await _auth_headers()
    q = f"name = '{name}' and mimeType = 'application/vnd.google-apps.folder' and trashed = false"
    if parent_id:
        q += f" and '{parent_id}' in parents"
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.get(
            "https://www.googleapis.com/drive/v3/files",
            headers=headers,
            params={"q": q, "fields": "files(id,name)"},
        )
        r.raise_for_status()
        files = r.json().get("files", [])
        if files:
            return files[0]["id"]
        # Create folder
        body: Dict[str, Any] = {
            "name": name,
            "mimeType": "application/vnd.google-apps.folder",
        }
        if parent_id:
            body["parents"] = [parent_id]
        r2 = await client.post(
            "https://www.googleapis.com/drive/v3/files",
            headers=headers,
            json=body,
        )
        r2.raise_for_status()
        return r2.json()["id"]


async def download_file(file_id: str) -> bytes:
    headers = await _auth_headers()
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.get(
            f"https://www.googleapis.com/drive/v3/files/{file_id}",
            headers=headers,
            params={"alt": "media"},
        )
        r.raise_for_status()
        return r.content


async def upload_file(name: str, content: bytes, mime: str, folder_id: Optional[str] = None) -> Dict:
    headers = await _auth_headers()
    metadata: Dict[str, Any] = {"name": name}
    if folder_id:
        metadata["parents"] = [folder_id]
    files = {
        "metadata": ("metadata", json.dumps(metadata), "application/json"),
        "file": (name, io.BytesIO(content), mime),
    }
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(
            "https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart",
            headers=headers,
            files=files,
        )
        r.raise_for_status()
        return r.json()


async def upload_json_database(name: str, data: Any, folder_id: Optional[str] = None) -> Dict:
    content = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
    return await upload_file(name, content, "application/json", folder_id)


async def sync_status() -> Dict:
    if not _token_store.get("access_token"):
        return {"connected": False}
    try:
        headers = await _auth_headers()
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.get(
                "https://www.googleapis.com/oauth2/v1/userinfo",
                headers=headers,
            )
            r.raise_for_status()
            info = r.json()
            folder_id = await get_or_create_folder(TYEBARA_FOLDER_NAME)
            files = await list_files(folder_id=folder_id)
            return {
                "connected": True,
                "user": info.get("email", ""),
                "folder": TYEBARA_FOLDER_NAME,
                "folder_id": folder_id,
                "files": files,
            }
    except Exception as e:
        return {"connected": False, "error": str(e)}
