import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "@/context/AuthContext";

export default function Register() {
  const { register } = useAuth();
  const [form, setForm] = useState({ name: "", promotion_name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const nav = useNavigate();
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setBusy(true);
    const res = await register(form);
    setBusy(false);
    if (res.ok) nav("/");
    else setError(res.error || "Sign up failed");
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-6">
      <div className="bv-panel p-8 w-full max-w-md">
        <h1 className="font-display text-4xl tracking-widest text-center mb-1">OPEN PROMOTION</h1>
        <p className="text-center font-hand text-base mb-5">Claim your roster. Run the show.</p>
        <form onSubmit={submit} className="space-y-3">
          <div>
            <label className="bv-label">YOUR NAME</label>
            <input data-testid="reg-name" className="bv-input" value={form.name} onChange={set("name")} required maxLength={40} />
          </div>
          <div>
            <label className="bv-label">PROMOTION NAME</label>
            <input data-testid="reg-promotion" className="bv-input" value={form.promotion_name} onChange={set("promotion_name")} placeholder="e.g. Chaos Wrestling Federation" required maxLength={40} />
          </div>
          <div>
            <label className="bv-label">EMAIL</label>
            <input data-testid="reg-email" className="bv-input" type="email" value={form.email} onChange={set("email")} required />
          </div>
          <div>
            <label className="bv-label">PASSWORD</label>
            <input data-testid="reg-password" className="bv-input" type="password" value={form.password} onChange={set("password")} minLength={6} required />
          </div>
          {error && <div data-testid="reg-error" className="bv-panel-sm bg-[var(--bv-red)] text-white p-2 font-bold text-sm">{error}</div>}
          <button data-testid="reg-submit" type="submit" disabled={busy} className="bv-btn bv-btn-blue w-full text-xl">
            {busy ? "OPENING..." : "OPEN DOORS"}
          </button>
        </form>
        <p className="text-center mt-5 text-sm">
          Already a booker? <Link to="/login" data-testid="link-login" className="font-bold underline">Sign in →</Link>
        </p>
      </div>
    </div>
  );
}
