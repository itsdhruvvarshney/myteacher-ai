import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  api,
  ApiError,
  loadAccount,
  message,
  type Account,
  type Preferences,
} from "./api";

const options = [
  [
    "interface_language",
    "Interface language",
    "इंटरफ़ेस की भाषा",
    ["english", "hindi"],
  ],
  [
    "language",
    "Learning language",
    "सीखने की भाषा",
    ["english", "hindi", "hinglish"],
  ],
  ["depth", "Explanation depth", "विवरण", ["concise", "detailed"]],
  ["pacing", "Pace", "गति", ["standard", "slow"]],
  ["example_choice", "Examples", "उदाहरण", ["standard", "more"]],
  [
    "text_size",
    "Text size",
    "अक्षर का आकार",
    ["standard", "large", "extra_large"],
  ],
] as const;
const hindi: Record<string, string> = {
  english: "अंग्रेज़ी",
  hindi: "हिन्दी",
  hinglish: "हिंग्लिश",
  concise: "संक्षिप्त",
  detailed: "विस्तृत",
  standard: "सामान्य",
  slow: "धीमी",
  more: "अधिक",
  large: "बड़ा",
  extra_large: "बहुत बड़ा",
};

export default function Settings({
  account,
  update,
}: {
  account: Account;
  update: (a: Account | null) => void;
}) {
  // Keep the original ETags with this edit even after a background refresh.
  const [{ profile, preferences }] = useState(account);
  const { session } = account;
  const navigate = useNavigate();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const hi = preferences.data.interface_language === "hindi";
  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = new FormData(event.currentTarget);
    const field = (key: string) => String(values.get(key) || "").trim() || null;
    const data = {
      field_of_study: field("field_of_study"),
      education_level: field("education_level"),
    };
    const prefs: Partial<Preferences> = Object.fromEntries(
      options.map(([name]) => [name, field(name)]),
    );
    prefs.narration = values.has("narration");
    prefs.reduced_motion = values.has("reduced_motion");
    setBusy(true);
    let profileSaved = false;
    try {
      if (
        data.education_level !== profile.data.education_level ||
        data.field_of_study !== profile.data.field_of_study
      ) {
        await api.save("profile", data, profile.etag, session.csrf_token);
        profileSaved = true;
      }
      await api.save(
        "preferences",
        prefs,
        preferences.etag,
        session.csrf_token,
      );
      update(await loadAccount());
      navigate("/dashboard", { replace: true });
    } catch (e) {
      if (e instanceof ApiError && e.status === 401) update(null);
      else
        setError(
          (profileSaved
            ? "Profile saved. Reload to check your preferences. "
            : "") + message(e),
        );
    } finally {
      setBusy(false);
    }
  }
  return (
    <form className="panel" onSubmit={save}>
      <span className="eyebrow">{hi ? "छात्र प्रोफ़ाइल" : "Student profile"}</span>
      <h1>{hi ? "आप कैसे सीखते हैं?" : "How do you learn?"}</h1>
      <p>
        {hi
          ? "सभी विकल्प वैकल्पिक हैं। इन्हें बाद में भी बदल सकते हैं।"
          : "Everything here is optional. You can change these settings anytime."}
      </p>
      <fieldset disabled={busy}>
        <legend>{hi ? "आपकी पढ़ाई" : "Your studies"}</legend>
        <label>
          {hi ? "शिक्षा स्तर" : "Education level"}
          <input
            name="education_level"
            maxLength={120}
            defaultValue={profile.data.education_level ?? ""}
          />
        </label>
        <label>
          {hi ? "विषय" : "Field of study"}
          <input
            name="field_of_study"
            maxLength={120}
            defaultValue={profile.data.field_of_study ?? ""}
          />
        </label>
      </fieldset>
      <fieldset disabled={busy}>
        <legend>{hi ? "प्राथमिकताएँ" : "Preferences"}</legend>
        {options.map(([name, en, label, choices]) => (
          <label key={name}>
            {hi ? label : en}
            <select name={name} defaultValue={preferences.data[name] ?? ""}>
              <option value="">{hi ? "चुना नहीं" : "No preference"}</option>
              {choices.map((option) => (
                <option key={option} value={option}>
                  {hi
                    ? hindi[option]
                    : option[0].toUpperCase() +
                      option.slice(1).replace("_", " ")}
                </option>
              ))}
            </select>
          </label>
        ))}
        <label className="check">
          <input
            type="checkbox"
            name="narration"
            defaultChecked={!!preferences.data.narration}
          />
          {hi ? "वाचन पसंद है" : "Prefer narration"}
        </label>
        <label className="check">
          <input
            type="checkbox"
            name="reduced_motion"
            defaultChecked={!!preferences.data.reduced_motion}
          />
          {hi ? "कम गति" : "Reduce motion"}
        </label>
      </fieldset>
      {error && (
        <p role="alert">
          {error}{" "}
          <button type="button" onClick={() => window.location.reload()}>
            Reload settings
          </button>
        </p>
      )}
      <footer>
        <button disabled={busy}>
          {busy ? "…" : hi ? "सहेजें" : "Save and continue"}
        </button>
        {!busy && (
          <Link to="/dashboard">{hi ? "अभी छोड़ें" : "Skip for now"}</Link>
        )}
      </footer>
    </form>
  );
}
