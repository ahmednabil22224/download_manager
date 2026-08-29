import { useMutation } from "@tanstack/react-query";

import { createDownload } from "../api/downloads";

export function useDownload() {
  return useMutation({
    mutationFn: ({ url, formatId, mediaType }: { url: string; formatId: string, mediaType: string }) =>
      createDownload(url, formatId, mediaType),
  });
}
