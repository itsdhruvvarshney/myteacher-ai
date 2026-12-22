import { useState } from "react";
import { root } from "../api";
import type { Page } from "./client";

const failures: Record<string, string> = {
  legacy: "This document was processed before visual previews were available.",
  timeout: "Rendering took too long. Try a shorter export.",
  count:
    "The converted slide count differed from the source. Export to PDF to preserve the order.",
  conversion:
    "The slide conversion failed. Try exporting the presentation as PDF.",
  storage: "The preview could not be stored. Try generating it again.",
  render:
    "This source could not be rendered within the preview limits. Try a simpler export.",
};

export function Visual({
  page,
  path,
  label,
}: {
  page: Page;
  path: string;
  label: string;
}) {
  const [zoom, setZoom] = useState(100);
  const [state, setState] = useState("loading");
  const [attempt, retry] = useState(0);
  const ready = state === "ready";
  return (
    <section aria-label="Visual preview" className="visual">
      <h2>{label} · Visual preview</h2>
      {page.preview === "available" ? (
        <>
          <div className="magnify" role="group" aria-label="Zoom controls">
            <button
              className="quiet"
              aria-label="Zoom out"
              disabled={!ready || zoom <= 50}
              onClick={() => setZoom(zoom - 25)}
            >
              −
            </button>
            <output aria-label="Zoom level">{zoom}%</output>
            <button
              className="quiet"
              aria-label="Zoom in"
              disabled={!ready || zoom >= 300}
              onClick={() => setZoom(zoom + 25)}
            >
              +
            </button>
            <button
              className="quiet"
              disabled={!ready}
              onClick={() => setZoom(100)}
            >
              Fit to width
            </button>
          </div>
          {state === "loading" && <p role="status">Loading {label}…</p>}
          {state === "failed" ? (
            <p role="alert">
              Preview unavailable. Check your connection and sign-in.{" "}
              <button
                onClick={() => {
                  setState("loading");
                  retry(attempt + 1);
                }}
              >
                Reload preview
              </button>
            </p>
          ) : (
            <div
              className="viewport"
              tabIndex={0}
              role="region"
              aria-label={label + " visual, scroll to pan"}
            >
              <img
                hidden={!ready}
                crossOrigin="use-credentials"
                src={root + path + "/preview?attempt=" + attempt}
                alt={
                  label +
                  " from the source document. Extracted content follows."
                }
                style={{ width: zoom + "%" }}
                onLoad={() => setState("ready")}
                onError={() => setState("failed")}
              />
            </div>
          )}
        </>
      ) : (
        <p role="status">{failures[page.preview ?? "legacy"]}</p>
      )}
    </section>
  );
}

export function Quality({ page, label }: { page: Page; label: string }) {
  const kinds = Array.from(new Set(page.media?.map((m) => m.kind)));
  const issue: Record<string, string> = {
    no_text:
      "No reliable text was found. This source may be blank or scanned. Try a text-based export.",
    image_only:
      "Only visual content was detected. No readable text was extracted. Use a version with selectable text or a transcript.",
    unreadable:
      "Text extraction failed. No text is available. Try a fresh export.",
    uncertain:
      "Text was extracted, but some characters may be incorrect. Verify them against the original.",
    visuals_excluded:
      "Text was extracted. Visual elements are not interpreted. Review the visual or request a description.",
  };
  return (
    <div className="quality" role="status">
      {label} · {issue[page.quality] ?? "Text extracted."}
      {page.media?.map(
        (m) =>
          m.alt && (
            <p key={m.reference_id}>
              {/\.(?:png|jpe?g|gif|tiff?|svg|emf|wmf|bmp|webp)$/i.test(
                m.alt.trim(),
              )
                ? "Source image filename"
                : "Source description"}{" "}
              · {m.alt}
            </p>
          ),
      )}
      {page.media?.map(
        (m) =>
          m.description && (
            <p key={m.reference_id}>
              Slide geometry · {m.description} Check direction and meaning in
              the original.
            </p>
          ),
      )}
      {kinds.length > 0 && (
        <p>
          Visual elements ({page.media?.length}) · {kinds.join(", ")}
          {kinds.includes("unsupported")
            ? " · Some structures have no text equivalent."
            : ""}
        </p>
      )}
    </div>
  );
}
