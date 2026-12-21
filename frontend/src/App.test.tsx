import { afterEach, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import App from "./App";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});
it("displays loading and a recoverable API outage without private data", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn(async () =>
      Response.json({ detail: "Temporarily unavailable" }, { status: 503 }),
    ),
  );
  render(
    <MemoryRouter initialEntries={["/dashboard"]}>
      <App />
    </MemoryRouter>,
  );
  expect(screen.getByRole("status").textContent).toContain("Loading");
  expect((await screen.findByRole("alert")).textContent).toContain(
    "Temporarily unavailable",
  );
  expect(screen.getByRole("button", { name: "Reload" })).toBeTruthy();
  expect(screen.queryByText("My learning")).toBeNull();
});

it("keeps the dashboard private when an edit discovers an expired session", async () => {
  const request = mount("/onboarding", true);
  const submit = await screen.findByRole("button", {
    name: "Save and continue",
  });
  request.mockResolvedValueOnce(
    Response.json({ detail: "Expired" }, { status: 401 }),
  );
  fireEvent.click(submit);
  expect(
    await screen.findByRole("heading", { name: "Welcome back" }),
  ).toBeTruthy();
  expect(screen.queryByDisplayValue("Math")).toBeNull();
});
function mount(path: string, authenticated = false) {
  const request = vi.fn(async (url: string) => {
    if (!authenticated)
      return Response.json({ detail: "Sign in required" }, { status: 401 });
    const data = url.endsWith("/session")
      ? { learner_id: "owner", csrf_token: "proof" }
      : url.endsWith("/profile")
        ? { field_of_study: "Math" }
        : { language: "english" };
    return Response.json({ data }, { headers: { ETag: '"v1"' } });
  });
  vi.stubGlobal("fetch", request);
  render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  );
  return request;
}
it("protects the dashboard and renders the login landmark", async () => {
  mount("/dashboard");
  expect(
    await screen.findByRole("heading", { name: "Welcome back" }),
  ).toBeTruthy();
  expect(screen.getByRole("main")).toBeTruthy();
  expect(screen.queryByText("My learning")).toBeNull();
});
it("blocks registration without an adult declaration", async () => {
  const request = mount("/register");
  fireEvent.click(
    await screen.findByRole("button", { name: "Continue to registration" }),
  );
  expect(screen.getByRole("alert").textContent).toContain("18");
  expect(
    screen.getByRole("checkbox", { name: "I’m 18 or older" }),
  ).toBeTruthy();
  expect(request).toHaveBeenCalledTimes(1);
});
it("rejects an invalid login redirect and allows retry", async () => {
  const request = mount("/login");
  const button = await screen.findByRole("button", { name: "Sign in" });
  request.mockResolvedValueOnce(
    Response.json({ data: { authorization_url: "javascript:void(0)" } }),
  );
  fireEvent.click(button);
  expect(await screen.findByRole("alert")).toBeTruthy();
  expect(button.hasAttribute("disabled")).toBe(false);
});
it("restores the session and clears the dashboard on logout", async () => {
  const request = mount("/login", true);
  expect(await screen.findByText("Math")).toBeTruthy();
  request.mockResolvedValueOnce(new Response(null, { status: 204 }));
  fireEvent.click(screen.getByRole("button", { name: "Sign out" }));
  expect(await screen.findByText("Welcome back")).toBeTruthy();
  expect(screen.queryByText("Math")).toBeNull();
});
it("offers labelled optional fields and a skip link", async () => {
  mount("/onboarding", true);
  expect(
    await screen.findByRole("combobox", { name: "Learning language" }),
  ).toBeTruthy();
  expect(screen.getByLabelText("Field of study")).toBeTruthy();
  fireEvent.click(screen.getByRole("link", { name: "Skip for now" }));
  expect(await screen.findByText("Math")).toBeTruthy();
});
