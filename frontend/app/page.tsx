"use client";

import { FormEvent, PointerEvent, useEffect, useState } from "react";
import {
  authRequest,
  deleteTrip,
  planTrip,
  renameTrip,
  saveTrip,
  savedTrips,
  SavedTrip,
  TripPlan,
  TripRequest,
} from "../lib/api";

const emptyRequest: TripRequest = {
  origin: "",
  destination: "",
  duration_days: 3,
  budget: 10000,
  interests: "",
};

export default function Home() {
  const [request, setRequest] = useState(emptyRequest);
  const [plan, setPlan] = useState<TripPlan | null>(null);
  const [trips, setTrips] = useState<SavedTrip[]>([]);
  const [token, setToken] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [authMode, setAuthMode] = useState<"login" | "register">("register");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  function handlePointerMove(event: PointerEvent<HTMLElement>) {
    event.currentTarget.style.setProperty("--pointer-x", `${event.clientX}px`);
    event.currentTarget.style.setProperty("--pointer-y", `${event.clientY}px`);
  }

  useEffect(() => {
    const storedToken = localStorage.getItem("travel_token") || "";
    const storedEmail = localStorage.getItem("travel_email") || "";
    setToken(storedToken);
    setEmail(storedEmail);
    if (storedToken) {
      savedTrips(storedToken).then(setTrips).catch(() => setTrips([]));
    }
  }, []);

  async function handleAuth(event: FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError("");
    try {
      const result = await authRequest(
        authMode === "register" ? "/auth/register" : "/auth/login",
        email,
        password,
      );
      setToken(result.access_token);
      localStorage.setItem("travel_token", result.access_token);
      localStorage.setItem("travel_email", result.email);
      setTrips(await savedTrips(result.access_token));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Authentication failed");
    } finally {
      setLoading(false);
    }
  }

  async function handlePlan(event: FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError("");
    try {
      setPlan(await planTrip(request));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not create a plan");
    } finally {
      setLoading(false);
    }
  }

  async function handleSave() {
    if (!token) {
      setError("Create an account or sign in before saving.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const saved = await saveTrip(request, token);
      setTrips((current) => [saved, ...current]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save trip");
    } finally {
      setLoading(false);
    }
  }

  async function handleDelete(id: number) {
    if (!token) return;
    await deleteTrip(id, token);
    setTrips((current) => current.filter((trip) => trip.id !== id));
  }

  async function handleRename(id: number, currentTitle: string) {
    if (!token) return;
    const title = window.prompt("New trip title", currentTitle)?.trim();
    if (!title) return;
    const updated = await renameTrip(id, title, token);
    setTrips((current) => current.map((trip) => (trip.id === id ? updated : trip)));
  }

  function logout() {
    setToken("");
    setTrips([]);
    localStorage.removeItem("travel_token");
    localStorage.removeItem("travel_email");
  }

  const mapUrl = `https://www.google.com/maps/dir/?api=1&origin=${encodeURIComponent(request.origin)}&destination=${encodeURIComponent(request.destination)}`;

  return (
    <main onPointerMove={handlePointerMove}>
      <div className="ambient ambient-one" />
      <div className="ambient ambient-two" />
      <div className="cursor-glow" />
      <header className="topbar">
        <a className="brand" href="#"><strong>Google Maps AI</strong><span>Smart road trip planner</span></a>
        <div>{token ? <><span>{email}</span><button onClick={logout}>Sign out</button></> : <span>Sign in to save trips</span>}</div>
      </header>

      <section className="hero">
        <div className="hero-copy">
          <p className="eyebrow"><span>✦</span> AI-POWERED TRAVEL PLANNING</p>
          <h1>Every great journey <em>starts with a plan.</em></h1>
          <p>Tell us where you want to go. Get a personalized itinerary, budget estimate, and route in one place.</p>
          <div className="hero-meta"><span>01 / PLAN</span><span>02 / EXPLORE</span><span>03 / REMEMBER</span></div>
        </div>
        <div className="hero-card">
          <div className="card-orbit" />
          <div className="route-map">
            <svg viewBox="0 0 280 180" aria-hidden="true">
              <path className="route-shadow" d="M18 142 C54 80 96 150 126 94 S198 45 256 78" />
              <path className="route-line" d="M18 142 C54 80 96 150 126 94 S198 45 256 78" />
              <circle cx="18" cy="142" r="7" /><circle cx="256" cy="78" r="7" />
            </svg>
          </div>
          <span>YOUR NEXT GETAWAY</span><strong>Plan less.<br />Explore more.</strong>
          <div className="card-index">N° 01</div>
        </div>
      </section>

      {!token && (
        <section className="auth-panel">
          <div><span className="section-number">01</span><strong>{authMode === "register" ? "Save your travel plans" : "Welcome back"}</strong><p>Create an account or sign in to keep itineraries safe.</p></div>
          <form onSubmit={handleAuth}>
            <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="Email address" required />
            <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Password (8+ characters)" minLength={8} required />
            <button disabled={loading}>{authMode === "register" ? "Create account" : "Sign in"}</button>
            <button type="button" className="link" onClick={() => setAuthMode(authMode === "register" ? "login" : "register")}>
              {authMode === "register" ? "I have an account" : "Create an account"}
            </button>
          </form>
        </section>
      )}

      {error && <div className="error">{error}</div>}

      <section className="planner">
        <form className="trip-form" onSubmit={handlePlan}>
          <div className="panel-heading"><span className="section-number">02</span><h2>Plan your road trip</h2></div>
          <label>Starting point<input value={request.origin} onChange={(e) => setRequest({ ...request, origin: e.target.value })} placeholder="e.g. Hyderabad" required /></label>
          <label>Destination<input value={request.destination} onChange={(e) => setRequest({ ...request, destination: e.target.value })} placeholder="e.g. Tirupati" required /></label>
          <div className="field-row">
            <label>Trip duration<input type="number" min={1} max={30} value={request.duration_days} onChange={(e) => setRequest({ ...request, duration_days: Number(e.target.value) })} /></label>
            <label>Total budget<input type="number" min={100} value={request.budget} onChange={(e) => setRequest({ ...request, budget: Number(e.target.value) })} /></label>
          </div>
          <label>What do you enjoy?<input value={request.interests} onChange={(e) => setRequest({ ...request, interests: e.target.value })} placeholder="Temples, food, sightseeing" /></label>
          <button className="primary-button" disabled={loading}><span>{loading ? "Planning..." : "Generate my trip plan"}</span><b>↗</b></button>
        </form>

        <div className="result">
          {!plan ? (
            <div className="empty"><div className="empty-pin">✦</div><h2>Your next adventure awaits</h2><p>Fill in your trip details and generate a personalized plan.</p><span>READY WHEN YOU ARE</span></div>
          ) : (
            <>
              <div className="result-head">
                <div><span className={`badge ${plan.source}`}>{plan.source}</span><h2>{plan.title}</h2><p>{plan.summary}</p></div>
                <button className="primary-button" onClick={handleSave} disabled={!token || loading}><span>Save trip</span><b>＋</b></button>
              </div>
              <div className="warnings">{plan.warnings.map((warning) => <p key={warning}>⚠ {warning}</p>)}</div>
              <div className="days">
                {plan.days.map((day) => (
                  <article key={day.day} style={{ "--day-index": day.day } as React.CSSProperties}>
                    <div><span>DAY {day.day}</span><h3>{day.theme}</h3><p>{day.route}</p></div>
                    <ul>{day.stops.map((stop) => <li key={stop.name}><strong>{stop.name}</strong><span>{stop.type} · {stop.duration}</span></li>)}</ul>
                    <b>Est. ₹{day.estimated_cost.toLocaleString("en-IN")}</b>
                  </article>
                ))}
              </div>
              <a className="map-link" href={mapUrl} target="_blank" rel="noreferrer">Open route in Google Maps →</a>
            </>
          )}
        </div>
      </section>

      {token && (
        <section className="saved">
          <div className="panel-heading"><span className="section-number">03</span><h2>Saved trips</h2></div>
          {trips.length === 0 ? <p>No saved trips yet.</p> : trips.map((trip) => (
            <article key={trip.id}>
              <div><strong>{trip.title}</strong><span>{trip.origin} → {trip.destination} · {trip.duration_days} days</span></div>
              <div><button onClick={() => handleRename(trip.id, trip.title)}>Rename</button><button onClick={() => handleDelete(trip.id)}>Delete</button></div>
            </article>
          ))}
        </section>
      )}

      <footer>Demo recommendations are illustrative. Verify live travel information before departure.</footer>
    </main>
  );
}

