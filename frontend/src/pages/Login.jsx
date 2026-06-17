import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "@/context/AuthContext";

export default function Login() {
  const { login } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const nav = useNavigate();

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setBusy(true);
    const res = await login(email, password);
    setBusy(false);
    if (res.ok) nav("/");
    else setError(res.error || "Login failed");
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-6">
      <div className="bv-panel p-8 w-full max-w-md relative">
        <div className="absolute -top-6 -left-4 burst" data-testid="login-burst">SHOW TIME!</div>
        <h1 className="font-display text-5xl tracking-widest text-center mb-1">BOOKERVERSE</h1>
        <p className="text-center font-hand text-lg mb-6">Step into the booker&apos;s chair.</p>
        <form onSubmit={submit} className="space-y-4">
          <div>
            <label className="bv-label">EMAIL</label>
            <input data-testid="login-email" className="bv-input" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
          </div>
          <div>
            <label className="bv-label">PASSWORD</label>
            <input data-testid="login-password" className="bv-input" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
          </div>
          {error && <div data-testid="login-error" className="bv-panel-sm bg-[var(--bv-red)] text-white p-2 font-bold text-sm">{error}</div>}
          <button data-testid="login-submit" type="submit" disabled={busy} className="bv-btn bv-btn-red w-full text-xl">
            {busy ? "BOOKING..." : "BOOK ME IN"}
          </button>
        </form>
        <p className="text-center mt-5 text-sm">
          New booker? <Link to="/register" data-testid="link-register" className="font-bold underline">Open a promotion →</Link>
        </p>
      </div>
    </div>
  );
}
