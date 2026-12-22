import { afterEach, expect, it, vi } from "vitest";
import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
} from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { Library, DocumentView } from "./Library";

const session = { learner_id: "owner", csrf_token: "csrf", expires_at: "" };
const item = {
  material_id: "abc",
  display_name: "Motion.pdf",
  format: "PDF",
  status: "ready",
  page_count: 2,
  size_bytes: 123,
  uploaded_at: "2026-01-01",
  operation_id: "job",
};
function mount(path = "/library", items: unknown[] = []) {
  const get = vi.fn(async (url: string) =>
    Response.json({
      data: url.includes("?") ? { items, max_bytes: 1024 } : item,
    }),
  );
  vi.stubGlobal("fetch", get);
  render(
    <MemoryRouter initialEntries={[path]}>
      <Routes>
        <Route path="/library" element={<Library session={session} />} />
        <Route
          path="/library/:id"
          element={<DocumentView session={session} />}
        />
      </Routes>
    </MemoryRouter>,
  );
  return get;
}
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});
it("loads a labelled picker and rejects unsupported, oversized and empty sources", async () => {
  mount();
  expect(screen.getByRole("status").textContent).toContain("Loading");
  expect(await screen.findByText(/library is empty/)).toBeTruthy();
  const input = screen.getByLabelText(/Drop a file/);
  for (const [name, data, error] of [
    ["x.docx", "x", "PDF"],
    ["a.pdf", "a".repeat(1025), "size"],
    ["a.pdf", "", "empty"],
  ]) {
    fireEvent.change(input, { target: { files: [new File([data], name)] } });
    expect(screen.getByRole("alert").textContent).toContain(error);
  }
});
it("handles drop, permission, real progress events and upload errors", async () => {
  mount();
  const input = await screen.findByLabelText(/Drop a file/);
  const xhr = {
    open: vi.fn(),
    send: vi.fn(),
    setRequestHeader: vi.fn(),
    upload: { onprogress: vi.fn() },
    onload: vi.fn(),
    status: 409,
    response: { detail: "Duplicate file" },
  };
  vi.stubGlobal(
    "XMLHttpRequest",
    class {
      constructor() {
        return xhr;
      }
    },
  );
  fireEvent.drop(input, {
    dataTransfer: { files: [new File(["x"], "lecture.pptx")] },
  });
  const submit = screen.getByRole("button", { name: "Upload document" });
  expect(submit.hasAttribute("disabled")).toBe(true);
  fireEvent.click(screen.getByRole("checkbox"));
  fireEvent.click(submit);
  expect(xhr.send).toHaveBeenCalled();
  const { act } = await import("@testing-library/react");
  act(() =>
    xhr.upload.onprogress({ lengthComputable: true, loaded: 42, total: 100 }),
  );
  expect(screen.getByRole("progressbar").getAttribute("value")).toBe("42");
  act(() => xhr.onload());
  expect((await screen.findByRole("alert")).textContent).toContain("Duplicate");
});
it("distinguishes a visual review from missing text, preview problems and failure", async () => {
  const entries = ["visuals", "partial", "no_text", "preview"].map(
    (review_reason) => ({
      ...item,
      material_id: review_reason,
      status: "needs_attention",
      review_reason,
    }),
  );
  mount("/library", [
    item,
    ...entries,
    { ...item, material_id: "bad", status: "failed" },
  ]);
  expect(
    await screen.findByText("Text extracted · Review visuals"),
  ).toBeTruthy();
  for (const label of [
    "Completed",
    "Partial or uncertain text",
    "No readable text",
    "Text extracted · Preview issue",
    "Failed",
  ]) {
    expect(screen.getByText(label)).toBeTruthy();
  }
});

it("announces queued and processing files in the library", async () => {
  mount("/library", [
    { ...item, status: "queued" },
    { ...item, material_id: "b", status: "processing" },
  ]);
  expect(await screen.findByText("Queued")).toBeTruthy();
  expect(screen.getByText("Processing")).toBeTruthy();
  expect(screen.getAllByRole("link", { name: "Motion.pdf" })).toHaveLength(2);
});
it("renders source-linked sections and flags unreadable pages", async () => {
  const get = mount("/library/abc");
  get.mockImplementation(async (url: string) =>
    Response.json({
      data: url.endsWith("structures")
        ? {
            metadata: {},
            quality: ["text", "no_text"],
            sections: [
              { reference_id: "1", text: "Motion", position: 2, level: 1 },
            ],
          }
        : url.endsWith("/2")
          ? { position: 2, quality: "no_text", blocks: [] }
          : {
              position: 1,
              quality: "text",
              blocks: [
                { text: "Velocity", kind: "paragraph", reference_id: "b" },
              ],
            },
    }),
  );
  expect(await screen.findByText("Velocity")).toBeTruthy();
  fireEvent.click(screen.getByText("Detected sections"));
  fireEvent.click(screen.getByRole("button", { name: /Motion · Page 2/ }));
  expect(await screen.findByText(/No reliable text/)).toBeTruthy();
  expect(screen.queryByText("Velocity")).toBeNull();
});
it("offers retry for an eligible failed operation", async () => {
  const get = mount("/library", [item]);
  get.mockResolvedValueOnce(
    Response.json({
      data: {
        ...item,
        status: "failed",
        can_retry: true,
        page_count: null,
        message: "Interrupted",
      },
    }),
  );
  fireEvent.click(await screen.findByText("Motion.pdf"));
  fireEvent.click(
    await screen.findByRole("button", { name: "Retry processing" }),
  );
  await waitFor(() =>
    expect(get).toHaveBeenCalledWith(
      expect.stringContaining("/operations/job/retry"),
      expect.objectContaining({ method: "POST" }),
    ),
  );
});

it("keeps visual source, zoom and extracted text synchronized and handles image errors", async () => {
  const get = mount("/library/abc");
  get.mockImplementation(async (url: string) => {
    const position = url.endsWith("/2") ? 2 : 1;
    return Response.json({
      data: url.endsWith("structures")
        ? { metadata: {}, quality: ["text", "image_only"], sections: [] }
        : {
            position,
            quality: position === 1 ? "text" : "image_only",
            preview: "available",
            blocks:
              position === 1
                ? [
                    {
                      text: "First source",
                      reference_id: "abc",
                      kind: "paragraph",
                    },
                  ]
                : [],
          },
    });
  });
  await screen.findByText("First source");
  const first = document.querySelector(".viewport img")!;
  expect(first.getAttribute("src")).toContain("/pages/1/preview");
  fireEvent.load(first);
  fireEvent.click(screen.getByLabelText("Zoom in"));
  expect(screen.getByText("125%")).toBeTruthy();
  fireEvent.click(screen.getByText("Fit to width"));
  expect(screen.getByText("100%")).toBeTruthy();
  fireEvent.click(screen.getByText("Next"));
  await screen.findByText(/Only visual content/);
  expect(screen.queryByText("First source")).toBeNull();
  const next = document.querySelector(".viewport img")!;
  expect(next.getAttribute("src")).toContain("/pages/2/preview");
  fireEvent.error(next);
  expect(screen.getByRole("alert").textContent).toContain(
    "Preview unavailable",
  );
  fireEvent.click(screen.getByText("Reload preview"));
  expect(
    document.querySelector(".viewport img")?.getAttribute("src"),
  ).toContain("attempt=1");
});

it("queues multiple formats sequentially and cancels the remaining transfers", async () => {
  mount();
  const input = await screen.findByLabelText(/Drop a file/);
  const transfers: FakeTransfer[] = [];
  class FakeTransfer {
    upload = {};
    open = vi.fn();
    setRequestHeader = vi.fn();
    send = vi.fn();
    onabort = () => {};
    abort = () => this.onabort();
    constructor() {
      transfers.push(this);
    }
  }
  vi.stubGlobal("XMLHttpRequest", FakeTransfer);
  fireEvent.change(input, {
    target: {
      files: [
        new File(["motion"], "terms.txt"),
        new File(["deck"], "physics.ppt"),
      ],
    },
  });
  expect(screen.getByText(/terms.txt/)).toBeTruthy();
  expect(screen.getByText(/physics.ppt/)).toBeTruthy();
  fireEvent.click(screen.getByRole("checkbox"));
  fireEvent.click(screen.getByRole("button", { name: "Upload documents" }));
  expect(transfers).toHaveLength(1);
  fireEvent.click(screen.getByRole("button", { name: "Cancel upload" }));
  expect((await screen.findByRole("alert")).textContent).toContain(
    "Upload stopped",
  );
  expect(transfers).toHaveLength(1);
  fireEvent.click(screen.getByRole("button", { name: "Retry upload" }));
  expect(transfers).toHaveLength(2);
  expect(transfers[1].setRequestHeader.mock.calls).toEqual(
    transfers[0].setRequestHeader.mock.calls,
  );
});

it("uses a revision-pinned paragraph and displays evidence without requesting a visual", async () => {
  const get = mount("/library/abc");
  get.mockImplementation(async (url: string) =>
    Response.json({
      data: url.endsWith("structures")
        ? {
            metadata: {},
            quality: ["text", "text"],
            sections: [],
            extraction_revision_id: "revision",
            topics: [
              {
                topic_id: "topic",
                position: 2,
                title: "Gravity",
                content_revision: 2,
                quality: "text",
                title_origin: "heading",
              },
            ],
          }
        : url.includes("/clo?")
          ? {
              objectives: [{ objective_id: "o", action: "Define gravity." }],
              concepts: [],
              prerequisites: [],
              assessment_blueprint: [],
              evidence: [
                {
                  position: 2,
                  order: 1,
                  text: "Gravity is a force.",
                  reference_id: "ref",
                  locator_kind: "paragraph",
                },
              ],
            }
          : url.includes("/pages/")
            ? { position: 2, quality: "text", blocks: [] }
            : { ...item, format: "TXT", page_count: 2 },
    }),
  );
  // The initial material response is already in flight. Refresh with the TXT fixture.
  cleanup();
  render(
    <MemoryRouter initialEntries={["/library/abc"]}>
      <Routes>
        <Route
          path="/library/:id"
          element={<DocumentView session={session} />}
        />
      </Routes>
    </MemoryRouter>,
  );
  fireEvent.click(await screen.findByText(/Gravity.*Revision/));
  expect(await screen.findByText("Define gravity.")).toBeTruthy();
  fireEvent.click(screen.getByRole("button", { name: /Go to paragraph/ }));
  expect(document.activeElement).toBe(screen.getByRole("combobox"));
  expect(
    get.mock.calls.some(([url]) => url.endsWith("/pages/2?revision=revision")),
  ).toBe(true);
  expect(document.querySelector(".viewport")).toBeNull();
});
