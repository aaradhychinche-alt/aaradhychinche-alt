import { execFile } from "node:child_process";
import { writeFile } from "node:fs/promises";
import { promisify } from "node:util";
import { listening, svg } from "./listening-card.mjs";

const run = promisify(execFile);
const track = await listening(async (url) => {
    try {
        const { stdout } = await run("curl", [
            "--fail", "--silent", "--show-error", "--max-time", "12",
            "--header", "Accept: application/json",
            "--user-agent", "GitHub profile listening card",
            url,
        ]);
        return { ok: true, json: async () => JSON.parse(stdout) };
    } catch (error) {
        console.error(error.stderr?.trim() || error.message);
        throw error;
    }
});
await writeFile(process.argv[2], svg(track), "utf8");
