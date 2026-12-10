import { Navigate, Route, Routes } from "react-router-dom";
import { AppShell } from "./components/AppShell";
import { ApprovalsPage } from "./pages/ApprovalsPage";
import { BriefingsPage } from "./pages/BriefingsPage";
import { ChatPage } from "./pages/ChatPage";
import { GoogleConnectedPage } from "./pages/GoogleConnectedPage";
import { SettingsPage } from "./pages/SettingsPage";

export default function App() {
  return (
    <Routes>
      <Route element={<AppShell />}>
        <Route index element={<ChatPage />} />
        <Route path="approvals" element={<ApprovalsPage />} />
        <Route path="briefings" element={<BriefingsPage />} />
        <Route path="settings" element={<SettingsPage />} />
        <Route path="google/connected" element={<GoogleConnectedPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}
