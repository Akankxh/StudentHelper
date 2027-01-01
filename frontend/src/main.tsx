import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Link, Navigate, Route, Routes } from "react-router-dom";
import "bootstrap/dist/css/bootstrap.min.css";
import "./styles.css";
import "./theme.css";
import Sky from "./components/Sky";
import { api } from "./api";
import Intake from "./pages/Intake";
import Assess from "./pages/Assess";
import Results from "./pages/Results";
import Admin from "./pages/Admin";
import Privacy from "./pages/Privacy";

// Runs once per page load. Counting must never block the app.
api.open().catch(() => {});

createRoot(document.getElementById("root")!).render(
  <StrictMode><BrowserRouter>
    <Sky />
    <header className="topbar d-print-none"><div className="container py-3 d-flex justify-content-between align-items-center gap-3">
      <Link to="/" className="brand">
        <img src="/favicon.svg" width="44" height="44" alt="" />
        <span><b>Stream<span>Helper</span></b><small>Pick your stream for the age of AI</small></span>
      </Link>
      <Link to="/" className="btn btn-sun" onClick={() => document.getElementById("start")?.scrollIntoView({ behavior: "smooth" })}>Take the quiz</Link>
    </div></header>
    <main className="container py-4 py-md-5">
      <Routes>
        <Route path="/" element={<Intake />} />
        <Route path="/assess" element={<Assess />} />
        <Route path="/results/:id" element={<Results />} />
        <Route path="/admin" element={<Admin />} />
        <Route path="/privacy" element={<Privacy />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </main>
    <footer className="container pb-4 text-center small d-print-none"><Link to="/privacy">Privacy and your data</Link> · ✦ Powered by AI</footer>
  </BrowserRouter></StrictMode>
);
