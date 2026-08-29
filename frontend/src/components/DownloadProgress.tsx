import type { DownloadJob } from "../types/download";

interface DownloadProgressProps {
  job: DownloadJob;
}

export function DownloadProgress({ job }: DownloadProgressProps) {
  if (job.status === "failed") {
    return (
      <section>
        <p>Download failed</p>

        {job.error && <p>{job.error}</p>}
      </section>
    );
  }

  if (job.status === "completed") {
    return (
      <section>
        <p>Download completed</p>
        <p>100%</p>
      </section>
    );
  }

  return (
    <section>
      <p>Status: {job.status}</p>

      <progress value={job.progress} max={100} />

      <span>{job.progress}%</span>
    </section>
  );
}
