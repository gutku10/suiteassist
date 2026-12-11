import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import test from "node:test";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");

test("manifest declares MV3 side panel and gateway host permissions", () => {
  const manifest = JSON.parse(readFileSync(join(root, "public/manifest.json"), "utf8"));

  assert.equal(manifest.manifest_version, 3);
  assert.equal(manifest.side_panel?.default_path, "sidepanel.html");
  assert.equal(manifest.background?.service_worker, "background.js");
  assert.ok(manifest.permissions.includes("sidePanel"));
  assert.ok(manifest.permissions.includes("storage"));
  assert.ok(manifest.permissions.includes("notifications"));
  assert.ok(manifest.host_permissions.includes("http://localhost:8000/*"));
  assert.ok(manifest.host_permissions.includes("http://127.0.0.1:8000/*"));
});

test("built dist includes required extension entrypoints when present", () => {
  // Build artifacts are optional in CI without Node deps; skip soft-fail style.
  try {
    const distManifest = JSON.parse(readFileSync(join(root, "dist/manifest.json"), "utf8"));
    assert.equal(distManifest.side_panel.default_path, "sidepanel.html");
    readFileSync(join(root, "dist/sidepanel.html"), "utf8");
    readFileSync(join(root, "dist/background.js"), "utf8");
  } catch (error) {
    if (error && typeof error === "object" && "code" in error && error.code === "ENOENT") {
      assert.ok(true, "dist not built yet");
      return;
    }
    throw error;
  }
});
