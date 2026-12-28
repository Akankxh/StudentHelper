import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Link, Navigate, Route, Routes } from "react-router-dom";
import "bootstrap/dist/css/bootstrap.min.css";
import "./styles.css";
import { api } from "./api";
import Intake from "./pages/Intake";
import Assess from "./pages/Assess";
import Results from "./pages/Results";
import Admin from "./pages/Admin";

// Runs once per page load. Counting must never block the app.
api.open().catch(() => {});

createRoot(document.getElementById("root")!).render(
  <StrictMode><BrowserRouter>
    <header className="topbar d-print-none"><div className="container py-3"><Link to="/">Stream Selection in the Age of AI</Link></div></header>
    <main className="container py-4 py-md-5">
      <Routes>
        <Route path="/" element={<Intake />} />
        <Route path="/assess" element={<Assess />} />
        <Route path="/results/:id" element={<Results />} />
        <Route path="/admin" element={<Admin />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </main>
  </BrowserRouter></StrictMode>
);
