const account = "https://api.listenbrainz.org/1/user/aaradhychinche";
const entity = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&apos;" };
const escape = (value) => String(value).replace(/[&<>"']/g, (char) => entity[char]);

async function readTrack(path, request) {
    const response = await request(`${account}/${path}`);
    if (!response.ok) throw new Error(`ListenBrainz HTTP ${response.status}`);
    const { payload } = await response.json();
    const metadata = payload?.listens?.[0]?.track_metadata;
    return metadata?.track_name && metadata?.artist_name ? metadata : null;
}

export async function listening(request) {
    let available = false;
    for (const [path, status] of [["playing-now", "Now playing"], ["listens?count=1", "Recently played"]]) {
        try {
            const track = await readTrack(path, request);
            available = true;
            if (track) return { status, title: track.track_name, artist: track.artist_name };
        } catch {
            // Fall back to listening history when the playback feed is temporarily unavailable.
        }
    }
    if (!available) throw new Error("ListenBrainz unavailable");
    return { status: "ListenBrainz", title: "Waiting for the first listen", artist: "YouTube Music" };
}

export function svg({ status, title, artist }) {
    const playing = status === "Now playing";
    return `<svg xmlns="http://www.w3.org/2000/svg" width="280" height="98" viewBox="0 0 280 98" role="img" aria-labelledby="title">
<title id="title">${escape(status)} · ${escape(title)} · ${escape(artist)}</title>
<defs><clipPath id="text"><rect x="56" y="15" width="211" height="72"/></clipPath></defs>
<rect x=".5" y=".5" width="279" height="97" rx="8" fill="#171820" stroke="#593b4d"/>
<rect x="13" y="28" width="32" height="38" rx="6" fill="#32232f"/>
<path d="M22 48v5m5-11v13m5-17v21m5-14v7" stroke="#ed89a2" stroke-width="1.7" stroke-linecap="round"/>
<g font-family="Arial,sans-serif" clip-path="url(#text)">
<circle cx="61" cy="25" r="3" fill="${playing ? "#ff93a8" : "#a76b85"}"/>
<text x="70" y="28" font-size="10.5" font-weight="700" fill="#ed9db4">${escape(status)}</text>
<text x="57" y="54" font-size="14" font-weight="700" fill="#fbf0f5">${escape(title)}</text>
<text x="57" y="74" font-size="12" fill="#d1bdca">${escape(artist)}</text>
</g>
</svg>\n`;
}
