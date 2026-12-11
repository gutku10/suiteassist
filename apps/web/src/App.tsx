import { Route, Routes } from "react-router-dom";
import { AppShell } from "./components/AppShell";
import { RequireOnboarding } from "./components/RequireOnboarding";
import { GoogleConnectedPage } from "./pages/GoogleConnectedPage";
import { OnboardingPage } from "./pages/OnboardingPage";

export default function App() {
  return (
    <Routes>
      <Route path="/welcome" element={<OnboardingPage />} />
      <Route path="/google/connected" element={<GoogleConnectedPage />} />
      <Route element={<RequireOnboarding />}>
        <Route path="/*" element={<AppShell />} />
      </Route>
    </Routes>
  );
}
