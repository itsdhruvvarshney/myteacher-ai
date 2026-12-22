import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { message, type Session } from "../api";
import { upload } from "./client";

export default function Upload({
  onFinish,
  max,
  session,
}: {
  onFinish: () => void;
  max: number;
  session: Session;
}) {
  const navigate = useNavigate();
  const [chosen, setChosen] = useState<
    { file: File; key: ReturnType<typeof crypto.randomUUID> }[]
  >([]);
  const [controller, control] = useState<AbortController>();
  const [current, show] = useState("");
  const [sent, completed] = useState(0);
  const [permission, setPermission] = useState(false);
  const [progress, setProgress] = useState<number>();
  const [error, setError] = useState("");
  const busy = progress !== undefined;
  function choose(files: FileList | null) {
    if (!files?.length || busy) return;
    const list = Array.from(files);
    setPermission(false);
    setChosen([]);
    completed(0);
    if (list.length > 10) setError("Choose up to ten documents at once.");
    else if (list.some((file) => !/[.](pdf|pptx?|txt)$/i.test(file.name)))
      setError("Choose PDF, PPT, PPTX or TXT files.");
    else if (list.some((file) => !file.size)) setError("Remove empty files.");
    else if (list.some((file) => file.size > max))
      setError("A file exceeds the size limit.");
    else {
      setChosen(list.map((file) => ({ file, key: crypto.randomUUID() })));
      setError("");
    }
  }
  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!chosen.length || !permission || busy) return;
    const abort = new AbortController();
    control(abort);
    setError("");
    const failed = [];
    const errors = [];
    for (const entry of chosen) {
      if (abort.signal.aborted) {
        failed.push(entry);
        continue;
      }
      show(entry.file.name);
      setProgress(0);
      try {
        const material = await upload(
          entry.file,
          session,
          entry.key,
          setProgress,
          abort.signal,
        );
        completed((n) => n + 1);
        if (chosen.length === 1) navigate("/library/" + material.material_id);
      } catch (e) {
        errors.push(entry.file.name + " · " + message(e));
        failed.push(entry);
      }
    }
    setError(errors.join(" "));
    setChosen(failed);
    setProgress(undefined);
    control(undefined);
    onFinish();
  }
  return (
    <form
      className="drop"
      onDragOver={(e) => e.preventDefault()}
      onDrop={(e) => {
        e.preventDefault();
        choose(e.dataTransfer.files);
      }}
      onSubmit={submit}
    >
      <label htmlFor="source">Drop a file here or choose a file</label>
      <p id="guidance">
        PDF, PPT, PPTX or UTF-8 TXT · Choose up to 10 files ·{" "}
        {Number((max / 1048576).toFixed(2))} MiB · 300 pages or slides per file,
        or 3,000 text paragraphs. Use selectable text. Scans need OCR before
        upload.
      </p>
      <input
        id="source"
        aria-describedby="guidance"
        type="file"
        multiple
        accept=".pdf,.pptx,.ppt,.txt"
        disabled={busy}
        onChange={(e) => {
          choose(e.target.files);
          e.target.value = "";
        }}
      />
      {sent > 0 && <p role="status">{sent} submitted for processing.</p>}
      {chosen.length > 0 && (
        <>
          <ul>
            {chosen.map(({ file, key }) => (
              <li key={key}>
                {file.name} · {file.name.split(".").pop()?.toUpperCase()} ·{" "}
                {Math.ceil(file.size / 1024)} KiB
              </li>
            ))}
          </ul>
          <label className="check">
            <input
              type="checkbox"
              disabled={busy}
              checked={permission}
              onChange={(e) => setPermission(e.target.checked)}
            />
            I have permission to upload this material.
          </label>
          <button disabled={!permission || busy}>
            {error
              ? "Retry upload"
              : chosen.length > 1
                ? "Upload documents"
                : "Upload document"}
          </button>
          {busy && (
            <button
              type="button"
              className="quiet"
              onClick={() => controller?.abort()}
            >
              Cancel upload
            </button>
          )}
          <div role="status">
            {busy ? (
              <>
                {current} ·{" "}
                <progress
                  aria-label="Upload progress"
                  max={100}
                  value={progress}
                />{" "}
                {progress === 100
                  ? "Saving privately…"
                  : progress + "% uploaded"}
              </>
            ) : (
              "Pending upload"
            )}
          </div>
        </>
      )}
      {error && <p role="alert">{error}</p>}
    </form>
  );
}
