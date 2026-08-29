from pathlib import Path
import re
import yt_dlp
from models.download import DownloadJob
from repositories.download_job import DownloadJobRepository
import time

class DownloaderService:
    def __init__(self):
        self.download_dir = Path("downloads")
        self.download_dir.mkdir(parents=True, exist_ok=True)
        self._download_paths = {}
        self.ffmpeg_location = (
            r"D:\Projects\Big Projects\Fullstack socialmedia"
            r"\Backend\ffmpeg\bin\ffmpeg.exe"
        )
        self._last_progress_update = {}
        self._progress_state = {}
        self.repository = DownloadJobRepository()

    # =====================================================
    # Download
    # =====================================================
    def download(self, job: DownloadJob):
        print(f"[DOWNLOADER] Starting download: {job.id}")

        try:
            self._progress_state[job.id] = { "streams": {}}
            info = self._extract_selected_info(job)
            title = self._sanitize_filename(info.get("title", "download"))
            output_base = self._get_available_base_path(title)
            self.repository.update_output_base(job.id, str(output_base))
            self._download_paths[job.id] = str(output_base)
            output_template = (f"{output_base}.%(ext)s")
            options = self._get_download_options(job=job, output_template=output_template)

            with yt_dlp.YoutubeDL(options) as ydl:
                            ydl.download([job.url])
                            
            job.file_path = self._get_final_file(output_base)
            
            self._print_download_meta(info, job)
            self._print_selected_formats(info, job)

            return job.file_path
        finally:
            self._progress_state.pop(job.id, None)
            self._last_progress_update.pop(job.id, None) 

    # =====================================================
    # yt-dlp
    # =====================================================
    def _extract_selected_info(self, job: DownloadJob):
        options = {"quiet": True, "no_warnings": True, "noplaylist": True, "format": self._build_format_selector(job)}

        with yt_dlp.YoutubeDL(options) as ydl:
            return ydl.extract_info(job.url, download=False)

    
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
        print(
                "[RAW PROGRESS]",
                {
                    "status": data.get("status"),
                    "format_id": (data.get("info_dict") or {}).get("format_id"),
                    "downloaded": data.get("downloaded_bytes"),
                    "total": data.get("total_bytes"),
                    "estimate": data.get("total_bytes_estimate"),
                    "percent": data.get("_percent_str"),
                }
            )

        status = data.get("status")

        if status != "downloading":
            return

        if status == "downloading":
            self._handle_downloading_progress(data, job)

        format_id = data.get("format_id")

        downloaded = data.get("downloaded_bytes", 0)
        
        total =  data.get("total_bytes") or data.get("total_bytes_estimate")

        if not total:
            return

        state = self._progress_state.setdefault(job.id, {"streams": {}})

        state["streams"][format_id] = {"downloaded": downloaded, "total": total,}

        total_downloaded = sum(stream["downloaded"] for stream in state["streams"].values())

        total_size = sum(stream["total"] for stream in state["streams"].values())

        if total_size:
            job.progress = min(int(total_downloaded * 100 / total_size), 100)


    # def _handle_downloading_progress(self, data, job: DownloadJob):
    #     total = data.get("total_bytes") or data.get("total_bytes_estimate")

    #     downloaded = data.get("downloaded_bytes", 0)

    #     if not total:
    #         return

    #     format_id = data.get("format_id") or "unknown"

    #     state = self._progress_state.setdefault(job.id, {})

    #     state["streams"][format_id] = {"downloaded": downloaded, "total": total}

    #     total_downloaded = sum(stream["downloaded"] for stream in state["streams"].values())

    #     total_size = sum(stream["downloaded"] for stream in state["streams"].values())
 
    #     progress = min(int(total_downloaded * 100 / total_size), 100)

    #     job.progress = progress

    #     now = time.monotonic()
    #     last_update = self._last_progress_update.get(job.id, 0)

    #     if now - last_update >= 1:
    #         print(
    #             f"[PROGRESS] job={job.id} "
    #             f"format={format_id} "
    #             f"{progress}%"
    #         )
    #         self.repository.update_progress(job.id, progress)
    #         self._last_progress_update[job.id] = now

    def _handle_downloading_progress(
        self,
        data,
        job: DownloadJob,
    ):
        status = data.get("status")

        # Ignore everything except an active download
        if status != "downloading":
            return

        percent = self._get_percent(data)

        if percent is None:
            return

        if percent >= 100:
            percent = 99

        progress = int(percent)

        job.progress = progress

        now = time.monotonic()

        last_update = self._last_progress_update.get(
            job.id,
            0,
        )

        if now - last_update < 1:
            return

        print(
            f"[PROGRESS] "
            f"job={job.id} "
            f"format={data.get('info_dict', {}).get('format_id')} "
            f"progress={progress}%"
        )

        self.repository.update_progress(
            job.id,
            progress,
        )

        self._last_progress_update[job.id] = now


    def _get_percent(self, data):

        percent = data.get("_percent_str")

        if not percent:
            return None

        percent = re.sub(
            r"\x1b\[[0-9;]*m",
            "",
            percent,
        )

        try:
            return float(
                percent.strip().replace("%", "")
            )
        except ValueError:
            return None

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

        return job.format_id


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


    def _print_download_meta(self, info, job: DownloadJob):
        print("\n" + "=" * 70)
        print("[DOWNLOADER] DOWNLOAD META")
        print("=" * 70)

        print("[META] Job ID:", job.id)
        print("[META] URL:", job.url)
        print("[META] Media type:", job.media_type)
        print("[META] Requested format:", job.format_id)

        print("[META] Video ID:", info.get("id"))
        print("[META] Title:", info.get("title"))
        print("[META] Duration:", info.get("duration"))
        print("[META] Ext:", info.get("ext"))
        print("[META] Resolution:", info.get("resolution"))
        print("[META] Width:", info.get("width"))
        print("[META] Height:", info.get("height"))
        print("[META] FPS:", info.get("fps"))
        print("[META] Video codec:", info.get("vcodec"))
        print("[META] Audio codec:", info.get("acodec"))

        print("[META] Format ID:", info.get("format_id"))
        print("[META] Format:", info.get("format"))

        print("=" * 70 + "\n")


    def _print_selected_formats(self, info, job: DownloadJob):
        print("\n[DOWNLOADER] AVAILABLE SELECTED FORMAT")
        print("-" * 70)

        requested_format = job.format_id

        for fmt in info.get("formats", []):
            if fmt.get("format_id") == requested_format:
                print(
                    {
                        "format_id": fmt.get("format_id"),
                        "ext": fmt.get("ext"),
                        "resolution": fmt.get("resolution"),
                        "width": fmt.get("width"),
                        "height": fmt.get("height"),
                        "fps": fmt.get("fps"),
                        "vcodec": fmt.get("vcodec"),
                        "acodec": fmt.get("acodec"),
                        "filesize": fmt.get("filesize"),
                        "filesize_approx": fmt.get("filesize_approx"),
                        "tbr": fmt.get("tbr"),
                        "protocol": fmt.get("protocol"),
                    }
                )

        print("-" * 70)


    # =====================================================
        # Clean download
    # =====================================================
    def get_download_path(self, job_id: str):
        return self._download_paths.get(job_id)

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
