import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import test from "node:test";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");

test("app.json names SuiteAssist and allows local cleartext/LAN HTTP", () => {
  const app = JSON.parse(readFileSync(join(root, "app.json"), "utf8")).expo;
  assert.equal(app.name, "SuiteAssist");
  assert.equal(app.android.usesCleartextTraffic, true);
  assert.equal(app.ios.infoPlist.NSAppTransportSecurity.NSAllowsLocalNetworking, true);
});

test("package depends on shared API client and AsyncStorage", () => {
  const pkg = JSON.parse(readFileSync(join(root, "package.json"), "utf8"));
  assert.ok(pkg.dependencies["@suiteassist/api-client"]);
  assert.ok(pkg.dependencies["@suiteassist/types"]);
  assert.ok(pkg.dependencies["@react-native-async-storage/async-storage"]);
  assert.ok(pkg.dependencies["@react-navigation/bottom-tabs"]);
});

test("session defaults target localhost gateway", () => {
  const source = readFileSync(join(root, "src/lib/session.ts"), "utf8");
  assert.match(source, /demo-user/);
  assert.match(source, /localhost:8000/);
  assert.match(source, /EXPO_PUBLIC_API_BASE_URL/);
});
