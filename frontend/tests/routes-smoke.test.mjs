import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";

const projectRoot = path.resolve(import.meta.dirname, "..");
const appRoutes = path.join(projectRoot, "src", "app", "routes.tsx");

assert.equal(fs.existsSync(appRoutes), true, "expected route skeleton file to exist");
console.log("routes smoke test passed");
