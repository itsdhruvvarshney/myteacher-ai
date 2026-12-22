import { useEffect, useRef, useState, type FormEvent } from "react";
import { Routes, Route, Navigate, Link, useLocation } from "react-router-dom";
import { api, ApiError, loadAccount, message, type Account } from "./api";
import Settings from "./Settings";
import { Library, DocumentView, RecentMaterials } from "./library/Library";

function Access({ register = false }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(
    useLocation().search === "?failed"
      ? "Sign-in was interrupted. Try again or create an account."
      : "",
  );
  async function start(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (register && !new FormData(event.currentTarget).has("adult")) {
      setError("Confirm you’re 18 or older to register.");
      return;
    }
    setBusy(true);
    try {
      const { data } = await api.start(register);
      const target = new URL(data.authorization_url);
      if (
        target.protocol !== "https:" &&
        !(
          target.protocol === "http:" &&
          target.hostname === "localhost" &&
          import.meta.env.DEV
        )
      )
        throw Error();
      window.location.assign(target.href);
    } catch (e) {
      setError(message(e));
      setBusy(false);
    }
  }
  return (
    <section className="welcome">
      <div className="cover" aria-hidden="true">
        <img src="/book.svg" alt="" />
      </div>
      <form onSubmit={start}>
        <span className="eyebrow">Student portal</span>
        <h1>{register ? "Create an account" : "Welcome back"}</h1>
        <p>
          {register
            ? "Choose Register on the next screen to set up your student account."
            : "Sign in with your student account to open your private dashboard."}
        </p>
        {register && (
          <label className="check">
            <input name="adult" type="checkbox" />
            I’m 18 or older
          </label>
        )}
        {error && <p role="alert">{error}</p>}
        <button disabled={busy}>
          {busy
            ? "Connecting…"
            : register
              ? "Continue to registration"
              : "Sign in"}{" "}
          <span aria-hidden="true">→</span>
        </button>
        <p>
          {register ? "Already registered? " : "New to MyTeacher AI? "}
          <Link to={register ? "/login" : "/register"}>
            {register ? "Sign in" : "Create an account"}
          </Link>
        </p>
      </form>
    </section>
  );
}

function Dashboard({ account }: { account: Account }) {
  const prefs = account.preferences.data;
  const hi = prefs.interface_language === "hindi";
  const profile = account.profile.data;
  return (
    <section className="panel">
      <span className="eyebrow">
        {hi ? "छात्र डैशबोर्ड" : "Student dashboard"}
      </span>
      <h1>{hi ? "मेरी पढ़ाई" : "My learning"}</h1>
      <Link to="/library">{hi ? "मेरी लाइब्रेरी" : "My Learning Library"} →</Link>
      <RecentMaterials />
      <h2>{hi ? "मेरी प्रोफ़ाइल" : "My profile"}</h2>
      <dl>
        {[
          [hi ? "शिक्षा स्तर" : "Education level", profile.education_level],
          [hi ? "विषय" : "Field of study", profile.field_of_study],
          [hi ? "सीखने की भाषा" : "Learning language", prefs.language],
          [
            hi ? "इंटरफ़ेस की भाषा" : "Interface language",
            hi ? "हिन्दी" : "English",
          ],
          [hi ? "विवरण" : "Explanation depth", prefs.depth],
          [hi ? "गति" : "Pace", prefs.pacing],
        ].map(([name, value]) => (
          <div key={name}>
            <dt>{name}</dt>
            <dd>{value || (hi ? "चुना नहीं" : "No preference")}</dd>
          </div>
        ))}
      </dl>
      <Link className="button" to="/onboarding">
        {hi ? "प्रोफ़ाइल बदलें" : "Edit profile"}
      </Link>
    </section>
  );
}

export default function App() {
  const [account, setAccount] = useState<Account | null>();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const location = useLocation();
  const generation = useRef(0);
  const channel = useRef<BroadcastChannel | null>(null);
  const hi = account?.preferences.data.interface_language === "hindi";
  useEffect(() => {
    document.documentElement.lang = hi ? "hi" : "en";
    document.documentElement.dataset.motion = account?.preferences.data.reduced_motion?"reduced":"standard";
    document.documentElement.dataset.size =
      account?.preferences.data.text_size || "standard";
  }, [hi, account]);
  useEffect(() => {
    let active = true;
    if (typeof BroadcastChannel !== "undefined") {
      channel.current = new BroadcastChannel("teacher-session");
      channel.current.onmessage = () => {
        generation.current++;
        setAccount(null);
        setError("");
      };
    }
    async function load() {
      const current = ++generation.current;
      try {
        const next = await loadAccount();
        if (active && current === generation.current) {
          setAccount(next);
          setError("");
        }
      } catch (e) {
        if (active && current === generation.current) {
          if (e instanceof ApiError && e.status === 401) setAccount(null);
          else {
            setAccount(undefined);
            setError(message(e));
          }
        }
      }
    }
    void load();
    const refresh = () => {
      if (document.visibilityState === "visible") void load();
    };
    const restored = (event: PageTransitionEvent) => {
      if (event.persisted) void load();
    };
    window.addEventListener("pageshow", restored);
    document.addEventListener("visibilitychange", refresh);
    return () => {
      active = false;
      channel.current?.close();
      window.removeEventListener("pageshow", restored);
      document.removeEventListener("visibilitychange", refresh);
    };
  }, []);
  useEffect(() => {
    document.querySelector("main")?.focus();
  }, [location.pathname]);
  async function logout() {
    if (!account) return;
    setBusy(true);
    try {
      await api.end(account.session.csrf_token);
      channel.current?.postMessage("signed-out");
      generation.current++;
      setAccount(null);
      setError("");
    } catch (e) {
      if (e instanceof ApiError && e.status === 401) setAccount(null);
      else setError(message(e));
    } finally {
      setBusy(false);
    }
  }
  return (
    <>
      <header>
        <Link className="logo" to="/">
          <svg aria-hidden="true" width="38" height="38" viewBox="0 0 40 40">
            <rect width="40" height="40" rx="12" fill="#493fc5" />
            <path
              d="M8 12q6-1 11 3v15q-5-4-11-3zm24 0q-6-1-11 3v15q5-4 11-3z"
              fill="white"
            />
          </svg>
          MyTeacher <b>AI</b>
        </Link>
        {account && (
          <button className="quiet" disabled={busy} onClick={logout}>
            {hi ? "साइन आउट" : "Sign out"}
          </button>
        )}
      </header>
      <main tabIndex={-1}>
        {error && (
          <p role="alert">
            {error}{" "}
            <button onClick={() => window.location.reload()}>Reload</button>
          </p>
        )}
        {account === undefined ? (
          !error && <p role="status">Loading…</p>
        ) : account ? (
          <Routes>
            <Route
              path="/onboarding"
              element={
                <Settings
                  key={account.session.learner_id}
                  account={account}
                  update={setAccount}
                />
              }
            />
            <Route
              path="/dashboard"
              element={<Dashboard account={account} />}
            />
            <Route
              path="/library"
              element={
                <Library
                  key={account.session.learner_id}
                  session={account.session}
                />
              }
            />
            <Route
              path="/library/:id"
              element={
                <DocumentView
                  key={account.session.learner_id + location.pathname}
                  session={account.session}
                />
              }
            />
            <Route path="*" element={<Navigate replace to="/dashboard" />} />
          </Routes>
        ) : (
          <Routes>
            <Route path="/login" element={<Access key="login" />} />
            <Route
              path="/register"
              element={<Access key="register" register />}
            />
            <Route path="*" element={<Navigate replace to="/login" />} />
          </Routes>
        )}
      </main>
    </>
  );
}
