import { DownloadProgress } from "./DownloadProgress";
import { useDownloadJob } from "../hooks/useDownloadJob";

export function DownloadItem({ jobId }: { jobId: string }) {
  const { data: job, isLoading } = useDownloadJob(jobId);

  function getCloudinaryDownloadUrl(url: string){
    return url.replace("/video/upload/", "/video/upload/fl_attachment/")
  }

  if (isLoading) {
    return (
      <div className="rounded-xl border border-slate-800 bg-slate-900 p-4">
        <div className="h-4 w-32 animate-pulse rounded bg-slate-800" />
        <div className="mt-4 h-2 w-full animate-pulse rounded bg-slate-800" />
      </div>
    );
  }

  if (!job) return null;

  return (
    <article className="rounded-xl border border-slate-800 bg-slate-900 p-4 shadow-sm">
      <div className="mb-4 flex items-center justify-between gap-4">
        <div className="min-w-0">
          <p className="truncate text-sm font-medium text-white">{job.id}</p>

          <p className="mt-1 text-xs text-slate-500">
            {job.media_type} • {job.format_id}
          </p>
        </div>

        {job.status === "completed" && job.file_url && (
          <a
            href={getCloudinaryDownloadUrl(job.file_url)}
            className="shrink-0 rounded-lg bg-blue-600 px-3 py-2 text-sm
              font-medium text-white transition hover:bg-blue-500
            ">
            Download
          </a>
        )}
      </div>

      <DownloadProgress job={job} />
    </article>
  );
}
