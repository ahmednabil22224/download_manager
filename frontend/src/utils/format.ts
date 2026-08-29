import type { Format } from "../types/download";

export function getUsefulFormats(formats: Format[]): Format[] {
  const useful = formats.filter((format) => {
    if (format.type === "video" || format.type === "video_audio") {
      return format.ext === "mp4" && format.height !== null;
    }

    if (format.type === "audio") {
      return format.ext === "m4a";
    }

    return false;
  });

  const unique = new Map<string, Format>();

  for (const format of useful) {
    const key = [format.type, format.ext, format.height, format.fps].join("-");

    const existing = unique.get(key);

    if (!existing || (format.tbr ?? 0) > (existing.tbr ?? 0)) {
      unique.set(key, format);
    }
  }

  return Array.from(unique.values());
}
