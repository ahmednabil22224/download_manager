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
  return (
    <div>
      {formats.map((format) => {
        const selected = format.id === selectedFormatId;

        return (
          <label key={format.id}>
            <input
              type="radio"
              name="format"
              value={format.id}
              checked={selected}
              onChange={() => onSelect(format)}
            />

            <span>
              {format.type === "audio"
                ? `${format.ext} Audio`
                : `${format.height}p ${format.ext}`}
            </span>

            {format.fps && <span> {format.fps} FPS</span>}

            {format.tbr && <span> {Math.round(format.tbr)} kbps</span>}
          </label>
        );
      })}
    </div>
  );
}
