import { writeFile } from "node:fs/promises";
import { listening, svg } from "./listening-card.mjs";

const track = await listening((url) => fetch(url, {
    headers: { Accept: "application/json", "User-Agent": "Aaradhy Chinche GitHub profile" },
    signal: AbortSignal.timeout(12000),
}));
await writeFile(process.argv[2], svg(track), "utf8");
