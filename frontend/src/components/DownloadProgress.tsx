import type { DownloadJob } from "../types/download";

interface DownloadProgressProps {
  job: DownloadJob;
}

export function DownloadProgress({ job }: DownloadProgressProps) {
  if (job.status === "failed") {
    return (
      <section className="rounded-xl border border-red-500/20 bg-red-500/5 p-4">
        <div className="flex items-center justify-between">
          <p className="font-medium text-red-400">Download failed</p>

          <span className="text-sm text-red-400">Failed</span>
        </div>

        {job.error && (
          <p className="mt-2 text-sm text-slate-400">{job.error}</p>
        )}
      </section>
    );
  }

  if (job.status === "completed") {
    return (
      <section className="rounded-xl border border-emerald-500/20 bg-emerald-500/5 p-4">
        <div className="flex items-center justify-between">
          <p className="font-medium text-emerald-400">Download completed</p>

          <span className="text-sm font-medium text-emerald-400">100%</span>
        </div>

        <div className="mt-3 h-2 overflow-hidden rounded-full bg-slate-800">
          <div className="h-full w-full rounded-full bg-emerald-500" />
        </div>
      </section>
    );
  }

  return (
    <section className="rounded-xl border border-slate-800 bg-slate-900 p-4">
      <div className="mb-3 flex items-center justify-between">
        <p className="text-sm font-medium text-slate-300">Downloading</p>

        <span className="text-sm font-medium text-blue-400">
          {job.progress}%
        </span>
      </div>

      <div className="h-2 overflow-hidden rounded-full bg-slate-800">
        <div
          className="h-full rounded-full bg-blue-500 transition-all duration-300"
          style={{
            width: `${job.progress}%`,
          }}
        />
      </div>

      <p className="mt-2 text-xs capitalize text-slate-500">{job.status}</p>
    </section>
  );
}
