import axios from "axios";

import type { DownloadJob, Format } from "../types/download";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
});

export const getFormats = async (url: string): Promise<Format[]> => {
  const response = await api.get<Format[]>("/formats", {
    params: { url },
  });

  return response.data;
};

export const createDownload = async (
  url: string,
  formatId: string,
  mediaType: string,
): Promise<DownloadJob> => {
  const response = await api.post<DownloadJob>("/downloads", {
    url,
    format_id: formatId,
    media_type: mediaType,
  });

  return response.data;
};

export const getDownload = async (jobId: string): Promise<DownloadJob> => {
  const response = await api.get<DownloadJob>(`/downloads/${jobId}`);

  return response.data;
};

export const getDownloadFileUrl = (jobId: string): string => {
  return `${api.defaults.baseURL}/downloads/${jobId}/file`;
};
