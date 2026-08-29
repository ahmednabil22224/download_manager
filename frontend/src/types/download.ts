export type FormatType = "video" | "audio" | "video_audio" | "other";

export interface Format {
  id: string;
  type: FormatType;
  ext: string | null;
  resolution: string | null;
  width: number | null;
  height: number | null;
  fps: number | null;
  filesize: number | null;
  tbr: number | null;
  vcodec: string | null;
  acodec: string | null;
}

export interface DownloadJob {
  id: string;
  url: string;
  format_id: string;
  media_type: "video" | "audio";
  status: "pending" | "downloading" | "completed" | "failed";
  progress: number;
  error: string | null;
  file_path: string | null;
}
