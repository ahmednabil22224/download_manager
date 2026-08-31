import { useState } from "react";
import { FormatList } from "../components/FormatList";
import { getUsefulFormats } from "../utils/format";
import { UrlInput } from "../components/UrlInput";
import { DownloadItem } from "../components/DownloadItem";
import { useDebounce } from "../hooks/useDebounce";
import { useDownload } from "../hooks/useDownload";
import { useFormats } from "../hooks/useFormats";
import { getFormatErrorMessage } from "../helpers/getFormatErrorMessage";
import type { Format } from "../types/download";

export function DownloaderPage() {
  const [url, setUrl] = useState("");
  const [selectedFormat, setSelectedFormat] = useState<Format | null>(null);

  const [jobIds, setJobIds] = useState<string[]>([]);

  const debouncedUrl = useDebounce(url, 2000);

  const { data: formatsData, isLoading, error } = useFormats(debouncedUrl);

  const { mutate: download, isPending } = useDownload();

  const formats =
    debouncedUrl === url ? getUsefulFormats(formatsData ?? []) : [];

  const handleDownload = () => {
    if (!selectedFormat) return;

    download(
      {
        url,
        formatId: selectedFormat.id,
        mediaType: selectedFormat.type,
      },
      {
        onSuccess: (job) => {
          setJobIds((prev) => [...prev, job.id]);
          setUrl("");
          setSelectedFormat(null);
        },
      },
    );
  };

  return (
    <main className="min-h-screen bg-slate-950 px-4 py-10 text-white">
      <div className="mx-auto max-w-4xl">
        {/* Header */}
        <header className="mb-10 text-center">
          <h1 className="text-4xl font-bold tracking-tight">
            Download Manager
          </h1>

          <p className="mt-3 text-slate-400">Download and manage your files</p>
        </header>

        {/* Downloader */}
        <section className="rounded-2xl border border-slate-800 bg-slate-900 p-6 shadow-xl">
          <UrlInput
            url={url}
            onChange={(value) => {
              setUrl(value);
              setSelectedFormat(null);
            }}
            loading={isLoading}
          />

          {error && (
            <p className="mt-3 rounded-lg bg-red-500/10 px-4 py-3 text-sm text-red-400">
              {getFormatErrorMessage(error)}
            </p>
          )}

          {formats.length > 0 && (
            <div className="mt-6">
              <h2 className="mb-3 text-lg font-semibold">Available formats</h2>

              <FormatList
                formats={formats}
                selectedFormatId={selectedFormat?.id}
                onSelect={setSelectedFormat}
              />

              {selectedFormat && (
                <button
                  disabled={isPending}
                  onClick={handleDownload}
                  className="mt-5 w-full rounded-xl bg-blue-600 px-5 py-3 font-semibold transition hover:bg-blue-500 disabled:cursor-not-allowed disabled:opacity-50">
                  {isPending ? "Starting..." : "Download"}
                </button>
              )}
            </div>
          )}
        </section>

        {/* Downloads */}
        {jobIds.length > 0 && (
          <section className="mt-10">
            <h2 className="mb-4 text-2xl font-semibold">Downloads</h2>

            <div className="space-y-4">
              {jobIds.map((jobId) => (
                <DownloadItem key={jobId} jobId={jobId} />
              ))}
            </div>
          </section>
        )}
      </div>
    </main>
  );
}