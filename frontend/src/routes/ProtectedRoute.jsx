import React from "react";
import { Navigate } from "react-router-dom";
import LoadingState from "../components/LoadingState";
import { useAuth } from "../hooks/useAuth";

export default function ProtectedRoute({ children }) {
  const { isAuthenticated, loading } = useAuth();

  if (loading) {
    return <LoadingState label="Checking your session..." />;
  }

  return isAuthenticated ? children : <Navigate replace to="/login" />;
}
