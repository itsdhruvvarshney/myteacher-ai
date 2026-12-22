import { useEffect, useState, useRef } from "react";
import { Link, useParams, useNavigate } from "react-router-dom";
import { message, request, type Session } from "../api";
import {
  labels,
  pending,
  unit,
  mutate,
  type Listing,
  type Material,
  type Structure,
  type Page,
} from "./client";
import { Visual, Quality } from "./Visual";
import Upload from "./Upload";
import "./library.css";

function useRead<T>(path: string, again?: (data: T) => boolean) {
  const [state, set] = useState<{ path: string; value?: T; error?: string }>({
    path,
  });
  const [rev, reload] = useState(0);
  useEffect(() => {
    let active = true;
    let timer: number;
    async function refresh() {
      try {
        const { data } = await request<T>(path);
        if (!active) return;
        set({ path, value: data });
        if (again?.(data)) timer = window.setTimeout(refresh, 2000);
      } catch (e) {
        if (active) set({ path, error: message(e) });
      }
    }
    void refresh();
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [path, rev, again]);
  const { value, error } =
    state.path === path ? state : { value: undefined, error: undefined };
  const notice = error ? (
    <p role="alert">
      {error}{" "}
      <button className="quiet" onClick={() => reload(rev + 1)}>
        Reload
      </button>
    </p>
  ) : !value ? (
    <div role="status" className="skeleton">
      Loading…
    </div>
  ) : null;
  return { value, notice, reload: () => reload(rev + 1) };
}

function Status({ item }: { item: Material }) {
  const reasons = {
    visuals: "Text extracted · Review visuals",
    partial: "Partial or uncertain text",
    no_text: "No readable text",
    preview: "Text extracted · Preview issue",
  };
  return (
    <span className={"status " + item.status}>
      {item.review_reason ? reasons[item.review_reason] : labels[item.status]}
    </span>
  );
}
function info(item: Material) {
  return [
    item.format,
    new Date(item.uploaded_at).toLocaleDateString(),
    item.page_count
      ? item.page_count +
        " " +
        unit(item).toLowerCase() +
        (item.page_count === 1 ? "" : "s")
      : null,
  ]
    .filter(Boolean)
    .join(" · ");
}
const polling = (data: Listing) => data.items.some(pending);
export function Library({ session }: { session: Session }) {
  const [history, showHistory] = useState(false);
  const [query, search] = useState("");
  const [offset, setOffset] = useState(0);
  const { value, notice, reload } = useRead<Listing>(
    "/materials?offset=" + offset + "&q=" + encodeURIComponent(query),
    polling,
  );
  return (
    <section className="panel library" lang="en">
      <Link to="/dashboard">← Dashboard</Link>
      <div className="intro">
        <div>
          <h1>My Learning Library</h1>
          <p>
            Keep your sources private, check the extracted text and explore
            suggested topics.
          </p>
        </div>
        <ShelfIcon />
      </div>

      {value && (
        <Upload onFinish={reload} session={session} max={value.max_bytes} />
      )}
      <h2>My documents</h2>
      <form
        role="search"
        className="lookup"
        onSubmit={(e) => {
          e.preventDefault();
          setOffset(0);
          search(String(new FormData(e.currentTarget).get("q")).trim());
        }}
      >
        <input
          name="q"
          aria-label="Search documents"
          type="search"
          maxLength={180}
          placeholder="Find by name"
        />
        <button className="quiet">Search</button>
        {query && (
          <button
            type="reset"
            onClick={() => {
              search("");
              setOffset(0);
            }}
          >
            Clear
          </button>
        )}
      </form>
      {notice}
      {value && (
        <>
          <div aria-live="polite">
            {!value.items.length ? (
              <p>
                {offset
                  ? "No more documents."
                  : query
                    ? "No matching documents."
                    : "Your library is empty. Upload your first document above."}
              </p>
            ) : (
              <ul className="documents">
                {value.items.map((item) => (
                  <li key={item.material_id}>
                    <span className={"badge " + item.format} aria-hidden="true">
                      {item.format}
                    </span>
                    <div>
                      <Link to={"/library/" + item.material_id}>
                        {item.display_name}
                      </Link>
                      <p>{info(item)}</p>
                    </div>
                    <Status item={item} />
                  </li>
                ))}
              </ul>
            )}
          </div>
          <footer>
            {offset > 0 && (
              <button onClick={() => setOffset(offset - 20)}>Previous</button>
            )}
            {value.more && (
              <button onClick={() => setOffset(offset + 20)}>Next</button>
            )}
          </footer>
        </>
      )}
      <details onToggle={(e) => showHistory(e.currentTarget.open)}>
        <summary>Retained attempt summaries</summary>
        {history && <History session={session} />}
      </details>
    </section>
  );
}

export function DocumentView({ session }: { session: Session }) {
  const { id } = useParams();
  const path = "/materials/" + encodeURIComponent(id || "");
  const { value: item, notice, reload } = useRead<Material>(path, pending);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [retain, keep] = useState(false);
  const dialog = useRef<HTMLDialogElement>(null);
  const [saved, notify] = useState("");
  const [deleting, setDeleting] = useState(false);
  const navigate = useNavigate();
  useEffect(() => {
    if (deleting) dialog.current?.showModal();
  }, [deleting]);
  async function action(method: string, name?: string) {
    if (!item || busy) return;
    setError("");
    notify("");
    setBusy(true);
    try {
      await mutate(
        session,
        method === "REBUILD"
          ? path + "/recompile"
          : method === "POST"
            ? "/operations/" + item.operation_id + "/retry"
            : method === "DELETE" && retain
              ? path + "?retain_summary=true"
              : path,
        method === "REBUILD" ? "POST" : method,
        name,
      );
      if (method === "DELETE") navigate("/library", { replace: true });
      else {
        reload();
        if (method === "PATCH") notify("Name saved.");
      }
    } catch (e) {
      setError(message(e));
    } finally {
      setBusy(false);
    }
  }
  return (
    <section className="panel library viewer" lang="en">
      <Link to="/library">← My Learning Library</Link>
      {notice}
      {item && (
        <>
          <h1>{item.display_name}</h1>
          <p>
            {info(item)} · {Math.ceil(item.size_bytes / 1024)} KiB
          </p>
          <div role="status" className="notice">
            <Status item={item} />{" "}
            {pending(item)
              ? "Preparing your document. You can return to the library."
              : item.message}
          </div>
          {item.can_retry && (
            <button disabled={busy} onClick={() => action("POST")}>
              Retry processing
            </button>
          )}
          {item.can_generate_preview && (
            <button disabled={busy} onClick={() => action("POST")}>
              Generate visual previews
            </button>
          )}
          {item.status === "failed" && (
            <Link to="/library">Upload a corrected copy</Link>
          )}
          {item.page_count && !pending(item) && (
            <Preview
              key={item.extraction_revision_id || item.status}
              item={item}
              path={path}
            />
          )}
          <details>
            <summary>Manage document</summary>
            {item.can_recompile && (
              <button
                disabled={busy}
                className="quiet"
                onClick={() => action("REBUILD")}
              >
                Recompile as a new revision
              </button>
            )}
            <form
              onSubmit={(e) => {
                e.preventDefault();
                void action(
                  "PATCH",
                  String(new FormData(e.currentTarget).get("name")),
                );
              }}
            >
              <label>
                Display name
                <input
                  name="name"
                  required
                  maxLength={180}
                  defaultValue={item.display_name}
                />
              </label>
              <button disabled={busy} className="quiet">
                Rename
              </button>
            </form>
            <p role="status">{saved}</p>
            <button
              type="button"
              disabled={busy}
              className="danger"
              onClick={() => {
                keep(false);
                setError("");
                setDeleting(true);
              }}
            >
              Delete document
            </button>
            {deleting && (
              <dialog
                ref={dialog}
                aria-labelledby="delete-title"
                onCancel={(event) => {
                  if (busy) event.preventDefault();
                }}
                onClose={() => setDeleting(false)}
              >
                <h2 id="delete-title">Delete {item.display_name}?</h2>
                <p>
                  Access ends immediately. All topics, previews and learning
                  revisions will be removed. Private file cleanup runs in the
                  background. Backup expiry may take longer. Copies on your
                  devices are unaffected. This cannot be undone.
                </p>
                <fieldset disabled={busy}>
                  <legend>Attempt history</legend>
                  <label className="check">
                    <input
                      name="history"
                      type="radio"
                      checked={!retain}
                      onChange={() => keep(false)}
                    />
                    Delete all related history
                  </label>
                  <label className="check">
                    <input
                      name="history"
                      type="radio"
                      checked={retain}
                      onChange={() => keep(true)}
                    />
                    Keep only attempt dates, types, scores and counts, if
                    available
                  </label>
                </fieldset>
                <p>
                  Retained summaries have no source links and do not count
                  toward progress. You can remove them from your library.
                </p>
                {error && <p role="alert">{error}</p>}
                <footer>
                  <button
                    disabled={busy}
                    onClick={() => dialog.current?.close()}
                  >
                    Cancel
                  </button>
                  <button
                    className="danger"
                    disabled={busy}
                    onClick={() => action("DELETE")}
                  >
                    Confirm deletion
                  </button>
                </footer>
              </dialog>
            )}
          </details>
          {!deleting && error && <p role="alert">{error}</p>}
        </>
      )}
    </section>
  );
}

function Preview({ path, item }: { path: string; item: Material }) {
  const { value, notice } = useRead<Structure>(path + "/extracted-structures");
  const [opened, openTopic] = useState<string>();
  const [pos, setPos] = useState(1);
  const total = item.page_count || 1;
  const name = unit(item);
  return (
    <>
      {notice}
      {value && (
        <>
          <p>
            {[
              value.metadata.title,
              value.metadata.author,
              value.metadata.language,
            ]
              .filter(Boolean)
              .join(" · ")}
          </p>
          {value.topics && (
            <section className="study">
              <h2>Learning topics</h2>
              {!value.topics.length ? (
                <p>
                  No independently usable topics yet. Check the sources below or
                  upload more explanatory text.
                </p>
              ) : (
                <p>
                  Suggested from readable text. Check each concept against its
                  source before studying.
                </p>
              )}
              {value.topics.map((t) => (
                <details
                  open={opened === t.topic_id}
                  key={t.topic_id}
                  onToggle={(e) => {
                    if (!e.currentTarget.open && opened === t.topic_id)
                      openTopic(undefined);
                    if (e.currentTarget.open) {
                      setPos(t.position);
                      openTopic(t.topic_id);
                    }
                  }}
                >
                  <summary>
                    {t.title} · {name} {t.position} · Revision{" "}
                    {t.content_revision}
                  </summary>
                  <p>
                    {t.title_origin === "heading"
                      ? "Source heading"
                      : "Inferred title"}{" "}
                    ·{" "}
                    {t.quality === "text"
                      ? "Text supported"
                      : "Partial coverage"}
                  </p>
                  {opened === t.topic_id && (
                    <TopicPanel
                      path={
                        path +
                        "/topics/" +
                        t.topic_id +
                        "/clo?revision=" +
                        value.extraction_revision_id
                      }
                      jump={setPos}
                    />
                  )}
                </details>
              ))}
            </section>
          )}
          {value.sections.length > 0 && (
            <details>
              <summary>Detected sections</summary>
              <p>Suggested from source headings. Check against the original.</p>
              <ol className="sections">
                {value.sections.map((s) => (
                  <li
                    key={s.reference_id}
                    style={{
                      paddingInlineStart: Math.min(4, s.level - 1) + "rem",
                    }}
                  >
                    <button
                      className="quiet"
                      onClick={() => setPos(s.position)}
                    >
                      {s.text} · {name} {s.position}
                    </button>
                  </li>
                ))}
              </ol>
            </details>
          )}
          <nav aria-label="Source navigation">
            <button
              className="quiet"
              disabled={pos === 1}
              onClick={() => setPos(pos - 1)}
            >
              Previous
            </button>
            <label>
              {name}
              <select
                value={pos}
                onChange={(e) => setPos(Number(e.target.value))}
              >
                {value.quality.map((q, i) => (
                  <option key={i} value={i + 1}>
                    {i + 1} of {total}
                    {q !== "text" ? " · Review" : ""}
                    {value.missing_previews?.includes(i + 1)
                      ? " · No visual"
                      : ""}
                  </option>
                ))}
              </select>
            </label>
            <button
              className="quiet"
              disabled={pos === total}
              onClick={() => setPos(pos + 1)}
            >
              Next
            </button>
          </nav>
          <Content
            key={pos}
            path={path + "/pages/" + pos}
            revision={value.extraction_revision_id}
            name={name}
          />
        </>
      )}
    </>
  );
}

function Content({
  path,
  name,
  revision,
}: {
  path: string;
  name: string;
  revision?: string;
}) {
  const { value, notice } = useRead<Page>(
    path + (revision ? "?revision=" + revision : ""),
  );
  const tables = value?.blocks.filter((block) => block.rows) ?? [];
  return (
    <div className={name === "Paragraph" ? "reading" : "spread"}>
      {notice}
      {value && (
        <>
          {name !== "Paragraph" && (
            <Visual
              path={path}
              page={value}
              label={name + " " + value.position}
            />
          )}
          <article className="paper">
            <h2>Extracted content</h2>
            <Quality page={value} label={name + " " + value.position} />
            {value.blocks.map((b) => (
              <div key={b.reference_id} dir="auto">
                {b.learning_use === "evidence" && (
                  <span className="source-tag">
                    Block {b.order} · Topic evidence
                  </span>
                )}
                {b.warning && (
                  <p className="warning">
                    Block {b.order} · {b.warning} Excluded from objectives.
                  </p>
                )}
                {b.uncertain && !b.warning && (
                  <strong>
                    Check notation or table structure against the original.
                    Excluded from objectives.
                  </strong>
                )}
                {b.kind === "notes" && <h3>Speaker notes</h3>}
                {b.kind === "heading" ? (
                  <h3>{b.text}</h3>
                ) : b.rows ? (
                  <div
                    className="table"
                    tabIndex={0}
                    role="region"
                    aria-label="Source table"
                  >
                    <table>
                      <caption>
                        {name} {b.position} · Table {tables.indexOf(b) + 1}
                      </caption>
                      <tbody>
                        {b.rows.map((r, i) => (
                          <tr key={i}>
                            {r.map((c, j) =>
                              i === 0 ? (
                                <th scope="col" key={j}>
                                  {c}
                                </th>
                              ) : (
                                <td key={j}>{c}</td>
                              ),
                            )}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : b.kind === "list" ? (
                  <ul
                    style={{
                      paddingInlineStart: Math.min(5, b.level || 1) + "rem",
                      listStyleType: /^\d+[.)]\s/.test(b.text)
                        ? "none"
                        : "disc",
                    }}
                  >
                    <li>{b.text.replace(/^[•●▪◦*\-]\s+/, "")}</li>
                  </ul>
                ) : (
                  <p>{b.text}</p>
                )}
              </div>
            ))}
          </article>
        </>
      )}
    </div>
  );
}

type LearningObject = {
  objectives: { objective_id: string; action: string }[];
  concepts: {
    concept_id: string;
    name: string;
    definition: string | null;
    origin: string;
  }[];
  prerequisites: { name: string; origin: string }[];
  evidence: {
    reference_id: string;
    position: number;
    order: number;
    text: string;
    locator_kind: string;
  }[];
  assessment_blueprint: { purpose: string; prompt: string; rubric: string }[];
};
function TopicPanel({
  path,
  jump,
}: {
  path: string;
  jump: (p: number) => void;
}) {
  const { value, notice } = useRead<LearningObject>(path);
  if (!value) return notice;
  return (
    <div className="outline">
      <div>
        <h3>What to practise</h3>
        <ul>
          {value.objectives.map((o) => (
            <li key={o.objective_id}>{o.action}</li>
          ))}
        </ul>
        <h3>Key concepts</h3>
        {value.concepts.map((c) => (
          <p key={c.concept_id}>
            <strong>{c.name}</strong> ·{" "}
            {c.definition || "Inferred from the passage"}
          </p>
        ))}
        <h3>Prior knowledge</h3>
        {value.prerequisites.length ? (
          value.prerequisites.map((p, i) => (
            <p key={i}>
              {p.name} · {p.origin}
            </p>
          ))
        ) : (
          <p>No prerequisite identified.</p>
        )}
        <details>
          <summary>Assessment blueprint · Draft</summary>
          {value.assessment_blueprint.map((a, i) => (
            <p key={i}>
              <strong>{a.purpose}</strong> · {a.prompt}
            </p>
          ))}
          <p>{value.assessment_blueprint[0]?.rubric}</p>
        </details>
      </div>
      <div>
        <h3>Source evidence</h3>
        {value.evidence.map((e) => (
          <blockquote key={e.reference_id}>
            {e.text}
            <br />
            <button
              className="quiet"
              onClick={() => {
                jump(e.position);
                document
                  .querySelector<HTMLSelectElement>(".viewer nav select")
                  ?.focus();
              }}
            >
              Go to {e.locator_kind} {e.position} · Block {e.order}
            </button>
          </blockquote>
        ))}
      </div>
    </div>
  );
}

export function RecentMaterials() {
  const { value, notice } = useRead<Listing>("/materials?limit=3", polling);
  return (
    <section className="recent" lang="en">
      <h2>Continue learning</h2>
      {notice}
      {value?.items.length === 0 && (
        <p>Open your library to add your first source.</p>
      )}
      {value?.items.map((item) => (
        <p key={item.material_id}>
          <Link to={"/library/" + item.material_id}>{item.display_name}</Link> ·{" "}
          <Status item={item} />
        </p>
      ))}
    </section>
  );
}

function ShelfIcon() {
  return (
    <svg
      aria-hidden="true"
      width="124"
      height="100"
      viewBox="0 0 124 100"
      fill="none"
      className="shelf"
    >
      <rect x="8" y="16" width="25" height="72" rx="5" fill="#493fb3" />
      <rect x="36" y="6" width="23" height="82" rx="5" fill="#137467" />
      <path d="M14 29h13m-13 6h13m16 39h9" stroke="white" strokeWidth="3" />
      <g transform="rotate(-20 98 86)">
        <rect x="86" y="20" width="24" height="68" rx="4" fill="#ffc66c" />
        <path d="M91 34h14m-14 40h14" stroke="#795017" strokeWidth="3" />
      </g>
      <path
        d="M4 89h114"
        stroke="#272448"
        strokeWidth="3"
        strokeLinecap="round"
      />
    </svg>
  );
}

type Summary = {
  id: string;
  attempted_on: string;
  kind: string;
  score: number | null;
  scorable: number;
  skipped: number;
  uncertain: number;
  invalidated: number;
};
function History({ session }: { session: Session }) {
  const [offset, page] = useState(0);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const { notice, value, reload } = useRead<{
    more: boolean;
    items: Summary[];
  }>("/retired-outcomes?offset=" + offset);
  async function erase(id: string) {
    if (!window.confirm("Permanently delete this attempt summary?")) return;
    setBusy(true);
    setError("");
    try {
      await mutate(session, "/retired-outcomes/" + id, "DELETE");
      reload();
    } catch (e) {
      setError(message(e));
    } finally {
      setBusy(false);
    }
  }
  return (
    <>
      {notice}
      {error && <p role="alert">{error}</p>}
      {value && !value.items.length && <p>No retained summaries here.</p>}
      {value?.items.map((s) => (
        <article key={s.id}>
          <h3>
            {s.attempted_on} · {s.kind.replace("_", " ")}
          </h3>
          <p>
            {s.score === null ? "Unscored" : s.score + "%"} · {s.scorable}{" "}
            scorable · {s.skipped} skipped · {s.uncertain} uncertain ·{" "}
            {s.invalidated} invalidated
          </p>
          <button
            className="danger"
            disabled={busy}
            onClick={() => erase(s.id)}
          >
            Delete summary
          </button>
        </article>
      ))}
      {offset > 0 && (
        <button onClick={() => page(offset - 20)}>Previous summaries</button>
      )}
      {value?.more && (
        <button onClick={() => page(offset + 20)}>More summaries</button>
      )}
    </>
  );
}
