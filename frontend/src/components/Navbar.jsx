import { NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "@/context/AuthContext";
import { useGame } from "@/context/GameContext";
import { LogOut, Calendar, Users, BookOpen, TrendingUp, Trophy, Sparkles, ListOrdered } from "lucide-react";

export default function Navbar() {
  const { user, logout } = useAuth();
  const { state } = useGame();
  const nav = useNavigate();

  const handleLogout = async () => {
    await logout();
    nav("/login");
  };

  const links = [
    { to: "/", label: "DESK", icon: Calendar, testId: "nav-dashboard" },
    { to: "/roster", label: "ROSTER", icon: Users, testId: "nav-roster" },
    { to: "/rankings", label: "RANKINGS", icon: ListOrdered, testId: "nav-rankings" },
    { to: "/book", label: "BOOK SHOW", icon: BookOpen, testId: "nav-book" },
    { to: "/stocks", label: "STOCK MKT", icon: TrendingUp, testId: "nav-stocks" },
    { to: "/shop", label: "SHOP", icon: Sparkles, testId: "nav-shop" },
    { to: "/history", label: "ARCHIVE", icon: Trophy, testId: "nav-history" },
  ];

  return (
    <header className="border-b-4 border-black bg-[var(--bv-cream)] sticky top-0 z-40">
      <div className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between gap-3 flex-wrap">
        <div className="flex items-center gap-3">
          <div className="bv-panel-sm px-3 py-1 bg-[var(--bv-red)] text-white">
            <span className="font-display text-2xl tracking-widest">BOOKERVERSE</span>
          </div>
          {state && (
            <div className="hidden md:flex items-center gap-2 font-mono text-xs">
              <span className="bv-label">WK</span>
              <span className="font-display text-2xl leading-none">{state.week}</span>
              <span className="bv-label ml-3">CASH</span>
              <span className="font-bold">${state.cash.toLocaleString()}</span>
              <span className="bv-label ml-3">FANS</span>
              <span className="font-bold">{state.fans.toLocaleString()}</span>
            </div>
          )}
        </div>

        <nav className="flex items-center gap-2 flex-wrap">
          {links.map((l) => (
            <NavLink
              key={l.to}
              to={l.to}
              data-testid={l.testId}
              end={l.to === "/"}
              className={({ isActive }) =>
                `bv-btn ${isActive ? "bv-btn-yellow" : "bv-btn-cream"} text-sm`
              }
            >
              <l.icon size={16} strokeWidth={3} />
              <span>{l.label}</span>
            </NavLink>
          ))}
          {user && (
            <button data-testid="nav-logout" className="bv-btn bv-btn-ink text-sm" onClick={handleLogout}>
              <LogOut size={16} strokeWidth={3} />
              OUT
            </button>
          )}
        </nav>
      </div>
    </header>
  );
}
