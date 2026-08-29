interface UrlInputProps {
  url: string;
  onChange: (e: string) => void;
  loading: boolean;
}

export function UrlInput({ url, onChange }: UrlInputProps) {
  return (
    <div>
      <input
        type="text"
        value={url}
        onChange={(event) => onChange(event.target.value)}
        placeholder="Paste video URL..."
      />
    </div>
  );
}
