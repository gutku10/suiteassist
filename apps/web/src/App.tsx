import { Route, Routes } from "react-router-dom";
import { AppShell } from "./components/AppShell";
import { RequireOnboarding } from "./components/RequireOnboarding";
import { GoogleConnectedPage } from "./pages/GoogleConnectedPage";
import { GoogleErrorPage } from "./pages/GoogleErrorPage";
import { OnboardingPage } from "./pages/OnboardingPage";

export default function App() {
  return (
    <Routes>
      <Route path="/welcome" element={<OnboardingPage />} />
      <Route path="/google/connected" element={<GoogleConnectedPage />} />
      <Route path="/google/error" element={<GoogleErrorPage />} />
      <Route element={<RequireOnboarding />}>
        <Route path="/*" element={<AppShell />} />
      </Route>
    </Routes>
  );
}
