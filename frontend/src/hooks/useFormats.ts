import { useQuery } from "@tanstack/react-query";

import { getFormats } from "../api/downloads";

export function useFormats(url: string) {
  return useQuery({
    queryKey: ["formats", url],

    queryFn: () => getFormats(url),

    enabled: Boolean(url.trim()),

    staleTime: 5 * 60 * 1000,

    gcTime: 30 * 60 * 1000,

    retry: false,
  });
}
