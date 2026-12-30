import { spawn } from "node:child_process";
import { setTimeout as sleep } from "node:timers/promises";
const url = "http://127.0.0.1:3096";
const server = spawn(
  process.execPath,
  ["node_modules/next/dist/bin/next", "start", "-H", "127.0.0.1", "-p", "3096"],
  { stdio: "inherit" },
);
try {
  for (let i = 0; i < 60; i++) {
    await sleep(500);
    if (server.exitCode !== null) throw Error("Server failed");
    if (
      await fetch(url)
        .then((r) => r.ok)
        .catch(() => false)
    )
      break;
  }
  const tests = spawn(
    process.execPath,
    ["node_modules/@playwright/test/cli.js", "test"],
    { stdio: "inherit" },
  );
  process.exitCode = await new Promise((resolve) =>
    tests.once("exit", (code) => resolve(code ?? 1)),
  );
} finally {
  server.kill();
}
