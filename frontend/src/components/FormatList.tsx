import type { Format } from "../types/download";

interface FormatListProps {
  formats: Format[];
  selectedFormatId: string | undefined;
  onSelect: (format: Format) => void;
}

export function FormatList({
  formats,
  selectedFormatId,
  onSelect,
}: FormatListProps) {
  const selectedFormat = formats.find(
    (format) => format.id === selectedFormatId,
  );

  const getFormatLabel = (format: Format) => {
    const ext = format.ext?.toUpperCase() ?? "Unknown";

    if (format.type === "audio") {
      return `${ext} Audio`;
    }

    return `${format.height ?? "Unknown"}p ${ext}`;
  };

  return (
    <div className="mt-4">
      <label
        htmlFor="format"
        className="mb-2 block text-sm font-medium text-slate-300">
        Format
      </label>

      <select
        id="format"
        value={selectedFormatId ?? ""}
        onChange={(event) => {
          const format = formats.find(
            (format) => format.id === event.target.value,
          );

          if (format) {
            onSelect(format);
          }
        }}
        className="
          w-full
          rounded-lg
          border border-slate-700
          bg-slate-950
          px-3 py-2
          text-sm
          text-white
          outline-none
          transition
          focus:border-blue-500
          focus:ring-2
          focus:ring-blue-500/20
        ">
        <option value="" disabled>
          Select a format
        </option>

        {formats.map((format) => (
          <option key={format.id} value={format.id}>
            {getFormatLabel(format)}
            {format.fps ? ` • ${format.fps} FPS` : ""}
            {format.tbr ? ` • ${Math.round(format.tbr)} kbps` : ""}
          </option>
        ))}
      </select>

      {selectedFormat && (
        <p className="mt-2 text-xs text-slate-500">
          Selected: {getFormatLabel(selectedFormat)}
        </p>
      )}
    </div>
  );
}
