import os, re, uuid, shutil, threading, subprocess, ipaddress, socket
from pathlib import Path
from urllib.parse import urlparse
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, HttpUrl, Field
import yt_dlp

BASE = Path(__file__).parent
OUT = BASE / "output"
OUT.mkdir(exist_ok=True)
jobs = {}
lock = threading.Lock()

app = FastAPI(title="Video to MP3 API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class ConvertRequest(BaseModel):
    url: HttpUrl
    bitrate: int = Field(default=192, ge=64, le=320)

def validate_public_url(raw: str):
    p = urlparse(raw)
    if p.scheme not in ("http", "https") or not p.hostname:
        raise ValueError("يسمح بروابط HTTP وHTTPS فقط")
    host = p.hostname.lower()
    if host in ("localhost",) or host.endswith(".local"):
        raise ValueError("هذا النطاق غير مسموح")
    try:
        addresses = socket.getaddrinfo(host, p.port or (443 if p.scheme == "https" else 80))
        for item in addresses:
            ip = ipaddress.ip_address(item[4][0])
            if not ip.is_global:
                raise ValueError("عنوان الشبكة غير مسموح")
    except socket.gaierror:
        raise ValueError("تعذر التحقق من عنوان الرابط")

def worker(job_id: str, url: str, bitrate: int):
    folder = OUT / job_id
    folder.mkdir(parents=True, exist_ok=True)
    template = str(folder / "source.%(ext)s")
    try:
        with lock: jobs[job_id]["status"] = "processing"
        opts = {
            "outtmpl": template,
            "format": "bestaudio/best",
            "noplaylist": True,
            "quiet": True,
            "no_warnings": True,
            "socket_timeout": 25,
            "max_filesize": 500 * 1024 * 1024,
        }
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            downloaded = Path(ydl.prepare_filename(info))
        # FFmpeg writes a normalized MP3 at the requested bitrate.
        target = folder / "audio.mp3"
        subprocess.run([
            "ffmpeg", "-y", "-i", str(downloaded), "-vn",
            "-codec:a", "libmp3lame", "-b:a", f"{bitrate}k",
            "-ar", "44100", str(target)
        ], check=True, capture_output=True, timeout=600)
        try: downloaded.unlink(missing_ok=True)
        except Exception: pass
        with lock:
            jobs[job_id].update(status="done", download_url=f"/api/jobs/{job_id}/download")
    except Exception as exc:
        shutil.rmtree(folder, ignore_errors=True)
        with lock:
            jobs[job_id].update(status="error", error=str(exc)[:500])

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.post("/api/convert")
def convert(req: ConvertRequest):
    raw = str(req.url)
    try: validate_public_url(raw)
    except ValueError as e: raise HTTPException(400, str(e))
    job_id = uuid.uuid4().hex
    with lock: jobs[job_id] = {"job_id": job_id, "status": "queued"}
    threading.Thread(target=worker, args=(job_id, raw, req.bitrate), daemon=True).start()
    return {"job_id": job_id, "status": "queued"}

@app.get("/api/jobs/{job_id}")
def status(job_id: str):
    with lock: data = jobs.get(job_id)
    if not data: raise HTTPException(404, "المهمة غير موجودة")
    return data

@app.get("/api/jobs/{job_id}/download")
def download(job_id: str):
    path = OUT / job_id / "audio.mp3"
    if not path.is_file(): raise HTTPException(404, "الملف غير جاهز")
    return FileResponse(path, media_type="audio/mpeg", filename="audio.mp3")
