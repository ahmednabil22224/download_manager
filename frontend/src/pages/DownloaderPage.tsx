import { useState } from "react";
import { FormatList } from "../components/FormatList";
import { getUsefulFormats } from "../utils/format";
import { UrlInput } from "../components/UrlInput";
import { DownloadProgress } from "../components/DownloadProgress";
import { useDebounce } from "../hooks/useDebounce";
import { useDownload } from "../hooks/useDownload";
import { useDownloadJob } from "../hooks/useDownloadJob";
import { useFormats } from "../hooks/useFormats";
import { getDownloadFileUrl } from "../api/downloads";
import { getFormatErrorMessage } from "../helpers/getFormatErrorMessage";
import type { Format } from "../types/download";

export function DownloaderPage() {
  const [url, setUrl] = useState("");
  const [selectedFormat, setSelectedFormat] = useState<Format | null>(null);
  const [jobId, setJobId] = useState<string | null>(null);

  const debouncedUrl = useDebounce(url, 2000);

  const { data: formatsData, isLoading, error } = useFormats(debouncedUrl);
  const { mutate: download, isPending } = useDownload();
  const { data: jobData } = useDownloadJob(jobId);

  const handleDownload = () => {
    if (!selectedFormat) return;
console.log(selectedFormat)
    download(
      {
        url,
        formatId: selectedFormat.id,
        mediaType: selectedFormat.type
      },
      { onSuccess: (job) => setJobId(job.id) },
    );
  };

  const formats =
    debouncedUrl === url ? getUsefulFormats(formatsData ?? []) : [];

  return (
    <main>
      <h1>Video Downloader</h1>

      <UrlInput
        url={url}
        onChange={(value) => {
          setUrl(value);
          setSelectedFormat(null);
        }}
        loading={isLoading}
      />

      {error && <p>{getFormatErrorMessage(error)}</p>}

      {formats.length > 0 && (
        <>
          <FormatList
            formats={formats}
            selectedFormatId={selectedFormat?.id}
            onSelect={setSelectedFormat}
          />

          {selectedFormat && (
            <button disabled={isPending} onClick={handleDownload}>
              {isPending ? "Starting..." : "Download"}
            </button>
          )}

          {jobData && <DownloadProgress job={jobData} />}

          {jobData?.status === "completed" && (
            <a href={getDownloadFileUrl(jobData.id)} download>
              Download File
            </a>
          )}
        </>
      )}
    </main>
  );
}
