import "@/App.css";
import { BrowserRouter, Routes, Route, Navigate, Outlet } from "react-router-dom";
import { Toaster } from "sonner";
import { AuthProvider, useAuth } from "@/context/AuthContext";
import { GameProvider } from "@/context/GameContext";
import Navbar from "@/components/Navbar";
import Login from "@/pages/Login";
import Register from "@/pages/Register";
import Dashboard from "@/pages/Dashboard";
import Roster from "@/pages/Roster";
import BookShow from "@/pages/BookShow";
import Rankings from "@/pages/Rankings";
import Stocks from "@/pages/Stocks";
import History from "@/pages/History";
import Shop from "@/pages/Shop";

function ProtectedLayout() {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="font-display text-4xl tracking-widest">LOADING...</div>
      </div>
    );
  }
  if (!user) return <Navigate to="/login" replace />;
  return (
    <GameProvider>
      <div className="min-h-screen">
        <Navbar />
        <main className="pb-16">
          <Outlet />
        </main>
      </div>
    </GameProvider>
  );
}

function PublicOnly({ children }) {
  const { user, loading } = useAuth();
  if (loading) return null;
  if (user) return <Navigate to="/" replace />;
  return children;
}

function App() {
  return (
    <div className="App">
      <AuthProvider>
        <BrowserRouter>
          <Toaster
            position="top-right"
            theme="light"
            toastOptions={{
              style: {
                background: "#FDFBF7",
                color: "#0A0A0A",
                border: "3px solid #0A0A0A",
                boxShadow: "4px 4px 0 0 #0A0A0A",
                fontFamily: "Work Sans, sans-serif",
                fontWeight: 700,
              },
            }}
          />
          <Routes>
            <Route path="/login" element={<PublicOnly><Login /></PublicOnly>} />
            <Route path="/register" element={<PublicOnly><Register /></PublicOnly>} />
            <Route element={<ProtectedLayout />}>
              <Route path="/" element={<Dashboard />} />
              <Route path="/roster" element={<Roster />} />
              <Route path="/rankings" element={<Rankings />} />
              <Route path="/book" element={<BookShow />} />
              <Route path="/stocks" element={<Stocks />} />
              <Route path="/shop" element={<Shop />} />
              <Route path="/history" element={<History />} />
            </Route>
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </div>
  );
}

export default App;
