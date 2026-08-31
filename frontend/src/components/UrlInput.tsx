interface UrlInputProps {
  url: string;
  onChange: (value: string) => void;
  loading?: boolean;
}

export function UrlInput({ url, onChange, loading = false }: UrlInputProps) {
  return (
    <div className="relative">
      <input
        type="url"
        value={url}
        onChange={(event) => onChange(event.target.value)}
        placeholder="Paste a URL..."
        className="
          w-full
          rounded-xl
          border border-slate-700
          bg-slate-950
          px-4 py-3.5
          pr-12
          text-white
          placeholder:text-slate-500
          outline-none
          transition
          focus:border-blue-500
          focus:ring-2
          focus:ring-blue-500/20
          disabled:cursor-not-allowed
          disabled:opacity-60
        "
        disabled={loading}
      />

      {loading && (
        <div
          className="
            absolute
            right-4
            top-1/2
            h-5
            w-5
            -translate-y-1/2
            animate-spin
            rounded-full
            border-2
            border-slate-600
            border-t-blue-500
          "
        />
      )}
    </div>
  );
}
