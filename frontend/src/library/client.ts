import { ApiError, root, request, type Session } from "../api";

export const labels = {
  queued: "Queued",
  processing: "Processing",
  ready: "Completed",
  needs_attention: "Needs attention",
  failed: "Failed",
};
export type Material = {
  material_id: string;
  format: "PDF" | "PPTX" | "TXT" | "PPT";
  display_name: string;
  status: keyof typeof labels;
  review_reason?: "visuals" | "partial" | "no_text" | "preview" | null;
  extraction_revision_id?: string;
  uploaded_at: string;
  size_bytes: number;
  page_count: number | null;
  operation_id: string;
  can_recompile?: boolean;
  can_retry: boolean;
  can_generate_preview?: boolean;
  message: string | null;
};
export type Listing = { items: Material[]; more: boolean; max_bytes: number };
export type Section = {
  reference_id: string;
  position: number;
  level: number;
  text: string;
};
export type Structure = {
  extraction_revision_id?: string;
  topics?: {
    topic_id: string;
    title: string;
    position: number;
    description: string;
    quality: string;
    content_revision: number;
    title_origin: string;
  }[];
  missing_previews?: number[];
  metadata: { title: string; author: string; language: string };
  sections: Section[];
  quality: string[];
};
export type Page = {
  preview?: string;
  media?: {
    alt?: string;
    description?: string | null;
    kind: string;
    order: number;
    position: number;
    reference_id: string;
  }[];
  position: number;
  quality: string;
  blocks: (Section & {
    order: number;
    kind: string;
    rows?: string[][];
    warning?: string;
    learning_use?: "source_only" | "evidence";
    uncertain?: boolean;
  })[];
};
export const pending = (m: Material) =>
  m.status === "queued" || m.status === "processing";
export const unit = (m: Material) =>
  m.format === "PDF" ? "Page" : m.format === "TXT" ? "Paragraph" : "Slide";

function proof(session: Session, key = crypto.randomUUID()) {
  return {
    "X-CSRF-Token": session.csrf_token,
    "Idempotency-Key": JSON.stringify(key),
  };
}

export function mutate(
  session: Session,
  path: string,
  method: string,
  name?: string,
) {
  return request(path, {
    method,
    headers: { ...proof(session), "Content-Type": "application/json" },
    body: name ? JSON.stringify({ display_name: name }) : undefined,
  });
}

export function upload(
  file: File,
  session: Session,
  key: ReturnType<typeof crypto.randomUUID>,
  progress: (value: number) => void,
  signal: AbortSignal,
) {
  return new Promise<Material>((resolve, reject) => {
    const body = new FormData();
    body.append(
      "metadata",
      JSON.stringify({
        display_name: file.name,
        permission_confirmed: true,
        declared_format: file.name.split(".").pop()?.toUpperCase(),
      }),
    );
    const fallback = /\.txt$/i.test(file.name)
      ? "text/plain"
      : /\.ppt$/i.test(file.name)
        ? "application/vnd.ms-powerpoint"
        : /\.pdf$/i.test(file.name)
          ? "application/pdf"
          : "application/vnd.openxmlformats-officedocument.presentationml.presentation";
    body.append(
      "file",
      file.type ? file : file.slice(0, file.size, fallback),
      file.name,
    );
    const xhr = new XMLHttpRequest();
    xhr.open("POST", root + "/materials/uploads");
    xhr.withCredentials = true;
    xhr.responseType = "json";
    xhr.timeout = 120000;
    for (const [k, v] of Object.entries(proof(session, key)))
      xhr.setRequestHeader(k, v);
    xhr.upload.onprogress = (e) => {
      if (e.lengthComputable) progress(Math.round((100 * e.loaded) / e.total));
    };
    xhr.onload = () => {
      if (xhr.status === 202 && xhr.response?.data?.material)
        resolve(xhr.response.data.material);
      else
        reject(
          new ApiError(
            xhr.status,
            xhr.response?.detail || "Upload failed. Check your file and retry.",
          ),
        );
    };
    xhr.onerror = xhr.ontimeout = () =>
      reject(
        new ApiError(
          0,
          "Upload interrupted. Retry the same file to confirm it.",
        ),
      );
    const cancel = () => xhr.abort();
    signal.addEventListener("abort", cancel, { once: true });
    xhr.onloadend = () => signal.removeEventListener("abort", cancel);
    xhr.onabort = () =>
      reject(
        new ApiError(0, "Upload stopped. Check the library before retrying."),
      );
    xhr.send(body);
  });
}
