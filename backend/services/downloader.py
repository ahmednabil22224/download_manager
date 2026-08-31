from pathlib import Path
import re
import yt_dlp
from models.download import DownloadJob
from repositories.download_job import DownloadJobRepository
from core.config import settings
import time

class DownloaderService:
    def __init__(self):
        self.download_dir = Path("downloads")
        self.download_dir.mkdir(parents=True, exist_ok=True)
        self._download_paths = {}
        self.ffmpeg_location = settings.FFMPEG_LOCATION
        self._last_progress_update = {}
        self._progress_state = {}
        self.repository = DownloadJobRepository()

    # =====================================================
    # Download
    # =====================================================
    def download(self, job: DownloadJob):
        print(f"[DOWNLOADER] Starting download: {job.id}")

        try:
            info = self._extract_info(job.url)
            title = self._sanitize_filename(info.get("title", "download"))
            output_base = self._get_available_base_path(title)
            self._download_paths[job.id] = str(output_base)
            self.repository.update_output_base(job.id, str(output_base))
            output_template = (f"{output_base}.%(ext)s")
            options = self._get_download_options(job=job, output_template=output_template)

            with yt_dlp.YoutubeDL(options) as ydl:
                            ydl.download([job.url])
                            
            job.file_path = self._get_final_file(output_base)

            return job.file_path
        
        finally: 
            self._progress_state.pop(job.id, None)
            self._last_progress_update.pop(job.id, None)

    # =====================================================
    # yt-dlp
    # =====================================================
    def _extract_info(self, url: str):
        options = {"quiet": True, "no_warnings": True, "noplaylist": True}

        with yt_dlp.YoutubeDL(options) as ydl:
            return ydl.extract_info(url, download=False)


    def _get_download_options(self, job: DownloadJob, output_template: str):
        return {
            "format": self._build_format_selector(job),
            "noplaylist": True,
            "ffmpeg_location": self.ffmpeg_location,
            "outtmpl": output_template,
            "ignoreerrors": False,
            "raise_download_error": True,
            "progress_hooks": [
                lambda data: self.progress_hook(data, job)
            ],
        }
    
    # =====================================================
    # Progress
    # =====================================================
    def progress_hook(self, data, job):
        status = data.get("status")

        if status != "downloading":
            return

        if status == "downloading":
            self._handle_downloading_progress(data, job)


    def _handle_downloading_progress(self, data, job: DownloadJob):
        downloaded = data.get("downloaded_bytes", 0)
        total = data.get("total_bytes")

        if total:
            progress = int(downloaded * 100 / total)

        else:
            percent = data.get("_percent_str")

            if not percent:
                return

            percent = re.sub(
                r"\x1b\[[0-9;]*m",
                "",
                percent,
            )

            try:
                progress = int(
                    float(percent.replace("%", "").strip())
                )
            except ValueError:
                return

        # 100% here means the current stream finished,
        # not necessarily the whole download.
        progress = min(progress, 99)

        job.progress = progress

        now = time.monotonic()
        last_update = self._last_progress_update.get(job.id, 0)

        if now - last_update >= 1:
            print(
                f"[PROGRESS] job={job.id} {progress}%"
            )

            self.repository.update_progress(
                job.id,
                progress,
            )

            self._last_progress_update[job.id] = now

    # =====================================================
    # Filename
    # =====================================================
    def _sanitize_filename(self, filename: str) -> str:
        filename = re.sub( r'[<>:"/\\|?*]', "", filename)

        filename = filename.strip(" .")

        return filename or "download"


    def _get_available_base_path(self, title: str) -> Path:
        number = 0

        while True:
            suffix = (
                ""
                if number == 0
                else f"_{number}"
            )

            base_path = self.download_dir / (f"{title}{suffix}")

            if not self._base_path_exists(base_path):
                return base_path

            number += 1


    def _base_path_exists(self, base_path: Path) -> bool:
        return any(base_path.parent.glob(f"{base_path.name}.*"))


    def get_download_path(self, job_id: str):
        return self._download_paths.get(job_id)

    # =====================================================
    # Output file
    # =====================================================
    def _get_final_file(
        self,
        output_base: Path,
    ) -> str:

        candidates = []

        for path in output_base.parent.glob(
            f"{output_base.name}.*"
        ):

            if path.suffix.lower() in {
                ".part",
                ".ytdl",
                ".temp",
            }:
                continue

            if path.is_file():
                candidates.append(path)

        if not candidates:
            raise FileNotFoundError(
                "Downloaded file was not found."
            )
        
        if len(candidates) > 1:
            raise RuntimeError(
                "Multiple downloaded files "
                "were found."
            )

        return str(candidates[0])

    # =====================================================
    def _build_format_selector(self, job: DownloadJob) -> str:
        if job.media_type == "video":
            return f"{job.format_id}+bestaudio"

        if job.media_type == "audio":
            return job.format_id

        raise ValueError(
            f"Unsupported media type: {job.media_type}"
        )


    def get_formats(self, url: str):
        options = {"quiet": True, "no_warnings": True, "noplaylist": True}

        with yt_dlp.YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=False)

        formats = []

        for fmt in info.get("formats", []):
            has_video = fmt.get("vcodec") not in (None, "none")
            has_audio = fmt.get("acodec") not in (None, "none")

            if has_video and has_audio:
                format_type = "video_audio"
            elif has_video:
                format_type = "video"
            elif has_audio:
                format_type = "audio"
            else:
                format_type = "other"

            formats.append({
                "id": fmt.get("format_id"),
                "type": format_type,
                "ext": fmt.get("ext"),
                "resolution": fmt.get("resolution"),
                "width": fmt.get("width"),
                "height": fmt.get("height"),
                "fps": fmt.get("fps"),
                "filesize": fmt.get("filesize"),
                "tbr": fmt.get("tbr"),
                "vcodec": fmt.get("vcodec"),
                "acodec": fmt.get("acodec"),
            })

        return formats

    # =====================================================
        # Clean download
    # =====================================================
    def cleanup_download(self, output_base: str):
        base = Path(output_base)

        for path in base.parent.glob(f"{base.name}*"):
            if not path.is_file():
                continue

            try:
                path.unlink()
                print(f"[CLEANUP] Deleted: {path}")
            except OSError as exc:
                print(f"[CLEANUP] Failed: {path} - {exc}")


downloader_service = DownloaderService()
