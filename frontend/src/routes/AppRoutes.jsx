import React, { lazy, Suspense } from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import AppErrorBoundary from "../components/AppErrorBoundary";
import LoadingState from "../components/LoadingState";
import AuthProvider from "../hooks/AuthProvider";
import ProtectedRoute from "./ProtectedRoute";

const Dashboard = lazy(() => import("../pages/Dashboard"));
const HistoryPage = lazy(() => import("../pages/HistoryPage"));
const ImageAnalyzer = lazy(() => import("../pages/ImageAnalyzer"));
const Login = lazy(() => import("../pages/Login"));
const MainLayout = lazy(() => import("../layouts/MainLayout"));
const NewsAnalyzer = lazy(() => import("../pages/NewsAnalyzer"));
const Register = lazy(() => import("../pages/Register"));

export default function AppRoutes() {
  return (
    <AppErrorBoundary>
      <BrowserRouter>
        <AuthProvider>
          <Suspense fallback={<LoadingState label="Loading workspace..." />}>
            <Routes>
              <Route element={<Login />} path="/login" />
              <Route element={<Register />} path="/register" />
              <Route
                element={
                  <ProtectedRoute>
                    <MainLayout />
                  </ProtectedRoute>
                }
                path="/"
              >
                <Route element={<Navigate replace to="/dashboard" />} index />
                <Route element={<Dashboard />} path="dashboard" />
                <Route element={<NewsAnalyzer />} path="news" />
                <Route element={<ImageAnalyzer />} path="images" />
                <Route element={<HistoryPage />} path="history" />
              </Route>
              <Route element={<Navigate replace to="/" />} path="*" />
            </Routes>
          </Suspense>
        </AuthProvider>
      </BrowserRouter>
    </AppErrorBoundary>
  );
}
