// npm run build → always produces the static demo export.
// Local development is `npm run dev` + the FastAPI backend; `next build`
// exists to produce the Pages artifact, which is demo-mode by definition.
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const nextBin = join(root, "node_modules", "next", "dist", "bin", "next");

const env = { ...process.env };
env.NEXT_PUBLIC_DEMO_MODE = env.NEXT_PUBLIC_DEMO_MODE ?? "true";
env.NEXT_PUBLIC_BASE_PATH = env.NEXT_PUBLIC_BASE_PATH ?? "";

const res = spawnSync(process.execPath, [nextBin, "build", "frontend"], {
  stdio: "inherit",
  env,
  cwd: root,
});
process.exit(res.status ?? 1);
