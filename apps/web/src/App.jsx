import { useMemo, useState } from "react";

const API = import.meta.env.VITE_API_URL ?? "http://localhost:8000/api/v1";

export default function App() {
  const [name, setName] = useState("Dalton");
  const [email, setEmail] = useState("dalton@example.com");
  const [password, setPassword] = useState("change-me-123");
  const [resumeText, setResumeText] = useState("5 years Python FastAPI PostgreSQL React");
  const [keywords, setKeywords] = useState("ai engineer, backend engineer, software engineer");
  const [matches, setMatches] = useState([]);
  const [dashboard, setDashboard] = useState(null);
  const [token, setToken] = useState("");
  const [log, setLog] = useState("Ready");

  const titles = useMemo(() => keywords.split(",").map((s) => s.trim()).filter(Boolean), [keywords]);

  function authHeaders() {
    return {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    };
  }

  async function register() {
    const response = await fetch(`${API}/auth/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, email, password }),
    });

    if (!response.ok) {
      setLog("Account exists, run Login");
      return;
    }

    const data = await response.json();
    setLog(`Registered ${data.email}`);
  }

  async function login() {
    const response = await fetch(`${API}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });

    if (!response.ok) {
      setLog("Login failed");
      return;
    }

    const data = await response.json();
    setToken(data.access_token);
    setLog("Logged in");
  }

  async function savePreferences() {
    await fetch(`${API}/onboarding/preferences`, {
      method: "POST",
      headers: authHeaders(),
      body: JSON.stringify({
        desired_titles: titles,
        keywords: titles,
        locations: ["remote", "new york", "san francisco"],
        remote_types: ["remote", "hybrid"],
        employment_types: ["full_time", "internship"],
        minimum_salary: 80000,
        auto_apply_enabled: true,
        minimum_fit_score: 80,
        daily_application_limit: 25,
      }),
    });
    setLog("Preferences saved");
  }

  async function parseResume() {
    await fetch(`${API}/resume/parse`, {
      method: "POST",
      headers: authHeaders(),
      body: JSON.stringify({ raw_text: resumeText }),
    });
    setLog("Resume parsed");
  }

  async function scoreJobs() {
    const response = await fetch(`${API}/jobs/matches`, { headers: authHeaders() });
    const data = await response.json();
    setMatches(data);
    setLog(`Scored ${data.length} jobs`);
  }

  async function runAutoApply() {
    const response = await fetch(`${API}/applications/auto-queue`, {
      method: "POST",
      headers: authHeaders(),
      body: JSON.stringify({ force: false }),
    });
    const data = await response.json();
    setLog(`Queued ${data.queued_count} applications`);
  }

  async function loadDashboard() {
    const response = await fetch(`${API}/applications/dashboard`, { headers: authHeaders() });
    const data = await response.json();
    setDashboard(data);
    setLog("Dashboard refreshed");
  }

  return (
    <main className="container">
      <section className="hero">
        <div>
          <h1>ApplyFlow</h1>
          <p>AI job matching + automatic applications with quality controls.</p>
        </div>
        <p><strong>Status:</strong> {log}</p>
      </section>

      <section className="grid">
        <article className="card">
          <h3>Candidate Setup</h3>
          <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Name" />
          <input value={email} onChange={(e) => setEmail(e.target.value)} placeholder="Email" />
          <input value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Password" type="password" />
          <textarea value={resumeText} onChange={(e) => setResumeText(e.target.value)} rows={5} />
          <input value={keywords} onChange={(e) => setKeywords(e.target.value)} placeholder="Preferred roles" />
          <button onClick={register}>Register</button>
          <button onClick={login}>Login</button>
          <button className="secondary" onClick={savePreferences}>Save Preferences</button>
          <button onClick={parseResume}>Parse Resume</button>
        </article>

        <article className="card">
          <h3>Automation</h3>
          <button onClick={scoreJobs}>Score Jobs</button>
          <button className="secondary" onClick={runAutoApply}>Auto Queue Applications</button>
          <button onClick={loadDashboard}>Refresh Dashboard</button>
          {dashboard && (
            <div className="stats">
              <div className="stat"><strong>{dashboard.total}</strong><br />Total</div>
              <div className="stat"><strong>{dashboard.submitted}</strong><br />Submitted</div>
              <div className="stat"><strong>{dashboard.interview}</strong><br />Interview</div>
              <div className="stat"><strong>{dashboard.offer}</strong><br />Offer</div>
              <div className="stat"><strong>{dashboard.response_rate}%</strong><br />Response</div>
              <div className="stat"><strong>{dashboard.offer_rate}%</strong><br />Offer Rate</div>
            </div>
          )}
        </article>
      </section>

      <section className="card">
        <h3>Top Match Scores</h3>
        <ul>
          {matches.slice(0, 15).map((match) => (
            <li key={match.job_id}>
              <strong>{match.title}</strong> at {match.company} - {match.final_score}%
            </li>
          ))}
        </ul>
      </section>
    </main>
  );
}
