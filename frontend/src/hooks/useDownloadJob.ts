import { useQuery } from "@tanstack/react-query";

import { getDownload } from "../api/downloads";

export function useDownloadJob(jobId: string | null) {
  return useQuery({
    queryKey: ["download", jobId],

    queryFn: () => getDownload(jobId!),

    enabled: Boolean(jobId),

    refetchInterval: (query) => {
      const job = query.state.data;

      if (!job) return 1000;

      if (job.status === "completed" || job.status === "failed") {
        return false;
      }

      return 1000;
    },
  });
}
