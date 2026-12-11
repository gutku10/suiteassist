import { Navigate, Outlet, useLocation } from "react-router-dom";
import { isOnboarded } from "../lib/session";

export function RequireOnboarding() {
  const location = useLocation();
  if (!isOnboarded()) {
    return <Navigate to="/welcome" replace state={{ from: location.pathname }} />;
  }
  return <Outlet />;
}
