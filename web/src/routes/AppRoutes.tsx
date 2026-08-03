import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";

import AuthLayout from "../layouts/AuthLayout";
import DashboardLayout from "../layouts/DashboardLayout";

import Login from "../pages/auth/Login";
import Register from "../pages/auth/Register";
import ForgotPassword from "../pages/auth/ForgotPassword";

import Dashboard from "../pages/dashboard/Dashboard";
import Chat from "../pages/dashboard/Chat";
import Documents from "../pages/dashboard/Documents";
import Analytics from "../pages/dashboard/Analytics";
import Settings from "../pages/dashboard/Settings";

// Connections
import GoogleDrivePage from "../pages/dashboard/GoogleDrivePage";
import SqlConnectionPage from "../pages/dashboard/SqlConnectionPage";

// Repository
import RepositoryPage from "@/pages/dashboard/RepositoryPage";

export default function AppRoutes() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Authentication */}
        <Route element={<AuthLayout />}>
          <Route
            index
            element={<Navigate to="/login" replace />}
          />

          <Route
            path="/login"
            element={<Login />}
          />

          <Route
            path="/register"
            element={<Register />}
          />

          <Route
            path="/forgot-password"
            element={<ForgotPassword />}
          />
        </Route>

        {/* Dashboard */}
        <Route element={<DashboardLayout />}>

          <Route
            path="/dashboard"
            element={<Dashboard />}
          />

          <Route
            path="/chat"
            element={<Chat />}
          />

          <Route
            path="/documents"
            element={<Documents />}
          />

          <Route
            path="/analytics"
            element={<Analytics />}
          />

          <Route
            path="/settings"
            element={<Settings />}
          />

          <Route
            path="/repositories/:repositoryId"
            element={<RepositoryPage />}
          />

          {/* Connections */}

          <Route
            path="/connections/google-drive"
            element={<GoogleDrivePage />}
          />

          <Route
            path="/connections/sql"
            element={<SqlConnectionPage />}
          />

        </Route>

        {/* 404 */}

        <Route
          path="*"
          element={<Navigate to="/login" replace />}
        />

      </Routes>
    </BrowserRouter>
  );
}