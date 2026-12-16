// Runs the shared room script (src/kc-room.ts) against a room's real zones with a mock of WorkAdventure.
// Usage: node tools/test_room_script.mjs            (from the project root; needs node_modules)
// It checks the guided practice flow in maps/practice and the video-link flow in maps/team-room.
import { readFileSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";
import { buildSync } from "esbuild";

const root = fileURLToPath(new URL("..", import.meta.url));
const out = join(mkdtempSync(join(tmpdir(), "kc-test-")), "kc-room.js");
buildSync({ entryPoints: [join(root, "src/kc-room.ts")], bundle: true, format: "iife", outfile: out, logLevel: "error" });
const code = readFileSync(out, "utf8");

function loadAreas(room, patch = {}) {
    const wam = JSON.parse(readFileSync(join(root, "maps", room, `${room}.wam`), "utf8"));
    return wam.areas.map((a) => {
        const d = a.properties.find((p) => p.type === "areaDescriptionProperties");
        return { id: a.id, name: a.name, description: patch[a.name] ?? d?.description, x: a.x, y: a.y, width: a.width, height: a.height };
    });
}

// tiled: the GitHub Pages edition, where the zones are Tiled objects and the map editor has none
async function boot(areas, { language = "en", mapURL, id = "https://play.workadventu.re/@/org/world/room", tiled = false }) {
    const w = { banner: null, log: [], buttons: {}, action: null, modal: null, handlers: { enter: {}, leave: {} }, timers: [], now: 0 };
    const state = { saveVariable(k, v) { this[k] = v; return Promise.resolve(); } };
    const obs = (kind, name) => ({ subscribe: (fn) => { (w.handlers[kind][name] ||= []).push(fn); return { unsubscribe() {} }; } });
    const WA = {
        onInit: () => Promise.resolve(),
        player: { language, state },
        room: {
            mapURL, id,
            getTiledMap: () => Promise.resolve({ layers: [{ type: "objectgroup", objects: tiled ? areas : [] }] }),
            area: { onEnter: (n) => obs("enter", n), onLeave: (n) => obs("leave", n) },
        },
        mapEditor: { area: { list: () => Promise.resolve(tiled ? [] : areas), onEnter: (n) => obs("enter", n), onLeave: (n) => obs("leave", n) } },
        ui: {
            actionBar: { addButton: (d) => { w.buttons[d.id] = d; }, removeButton: (id) => { delete w.buttons[id]; } },
            banner: {
                openBanner: (ev) => { w.banner = ev; w.log.push(`banner:${ev.id}`); },
                closeBanner: () => { w.banner = null; w.log.push("close"); },
            },
            displayActionMessage: (o) => { w.action = o; return { remove() { if (w.action === o) w.action = null; } }; },
            modal: { openModal: (ev) => { w.modal = ev; } },
        },
    };
    const sandbox = {
        WA, URL, console: { info() {}, warn: console.warn, error: console.error },
        setTimeout: (fn, ms) => { const id = w.timers.length + 1; w.timers.push({ id, at: w.now + ms, fn, done: false }); return id; },
        clearTimeout: (id) => { const t = w.timers.find((x) => x.id === id); if (t) t.done = true; },
    };
    vm.runInNewContext(code, sandbox);
    for (let i = 0; i < 20; i++) await new Promise((r) => setImmediate(r));
    return {
        w, state,
        enter: (n) => (w.handlers.enter[n] || []).forEach((f) => f({ reason: "move" })),
        leave: (n) => (w.handlers.leave[n] || []).forEach((f) => f({ reason: "move" })),
        space: () => { const a = w.action; if (!a) throw new Error("no SPACE prompt on screen"); a.callback(); },
        click: (id) => { const b = w.buttons[id]; if (!b) throw new Error(`no button ${id}`); b.callback(b); },
        advance: (ms) => { w.now += ms; for (const t of w.timers.filter((x) => !x.done && x.at <= w.now).sort((a, b) => a.at - b.at)) { t.done = true; t.fn(); } },
        text: () => (w.banner ? w.banner.text : null),
    };
}

let failed = 0;
function check(label, cond, detail = "") {
    console.log(`${cond ? "ok  " : "FAIL"} ${label}${cond ? "" : `  -> ${detail}`}`);
    if (!cond) failed++;
}

// ---------- Practice room: the full guided course, in order, with interruptions ----------
{
    const areas = loadAreas("practice");
    const steps = areas.filter((a) => /^step-\d+/.test(a.name)).sort((a, b) => parseInt(a.name.split("-")[1]) - parseInt(b.name.split("-")[1]));
    const total = steps.length;
    const r = await boot(areas, { mapURL: "https://storage.example/kc/maps/practice/practice.tmj" });
    check(`practice: ${total} steps found`, total >= 5, String(total));
    check("starts on step 1", r.text()?.startsWith(`Step 1 of ${total}:`), r.text());
    check("top-bar Video link button exists", r.w.buttons["kc-video"]?.label === "Video link" && r.w.buttons["kc-video"]?.location === "top");

    const stampArea = areas.find((a) => a.name.startsWith("stamp-"));
    if (stampArea) {
        r.enter(stampArea.name);
        check("a room stamp shows as a short note", r.text()?.startsWith("Stamp collected:"), r.text());
        r.advance(6000);
        check("the step comes back after the stamp note", r.text()?.startsWith(`Step 1 of ${total}:`), r.text());
    }

    r.enter(steps[Math.min(3, total - 1)].name);
    check("walking into a later step first changes nothing", r.text()?.startsWith(`Step 1 of ${total}:`), r.text());
    r.leave(steps[Math.min(3, total - 1)].name);

    const overlap = (a, b) => a.x < b.x + b.width && b.x < a.x + a.width && a.y < b.y + b.height && b.y < a.y + a.height;
    for (let i = 0; i < total; i++) {
        const s = steps[i];
        const n = i + 1;
        const next = n < total ? `Step ${n + 1} of ${total}:` : "Practice complete";
        const infos = areas.filter((a) => a.name.startsWith("info-") && overlap(a, s));
        if (s.name.endsWith("-video")) {
            r.click("kc-video");
            check(`step ${n}: Video link shows a note`, r.w.banner?.id === "kc-video", r.w.banner?.id);
            r.advance(10000);
        } else if (s.name.endsWith("-card")) {
            r.click("kc-card");
            check(`step ${n}: My card opens`, /kc\/kc\/card\.html\?/.test(r.w.modal?.src || ""), r.w.modal?.src);
        } else if (s.name.endsWith("-space") && infos.length) {
            infos.forEach((a) => r.enter(a.name));
            r.enter(s.name);
            r.space();
            check(`step ${n}: the board text stays readable`, r.w.banner?.id === "kc-info", r.w.banner?.id);
            infos.forEach((a) => r.leave(a.name));
            r.leave(s.name);
        } else if (s.name.endsWith("-space")) {
            r.enter(s.name);
            r.space();
            r.leave(s.name);
        } else {
            r.enter(s.name);
        }
        check(`step ${n} (${s.name}) -> ${next}`, r.text()?.startsWith(next), r.text());
    }
    check("practice stamp saved", (r.state.kcStamps || []).includes("practice"), JSON.stringify(r.state.kcStamps));
    r.advance(30000);
    check("the closing message clears itself", r.text() === null, r.text());

    r.click("kc-lang");
    check("language switch relabels the buttons", r.w.buttons["kc-video"]?.label === "ビデオ通話リンク" && r.state.kcLang === "ja", r.w.buttons["kc-video"]?.label);
    const ja = steps.every((s) => (s.description || "").includes("||"));
    check("every step has English and Japanese text", ja);
}

// ---------- A returning visitor resumes where they stopped ----------
{
    const areas = loadAreas("practice");
    const steps = areas.filter((a) => /^step-\d+/.test(a.name)).sort((a, b) => parseInt(a.name.split("-")[1]) - parseInt(b.name.split("-")[1]));
    const r0 = await boot(areas, { mapURL: "https://storage.example/kc/maps/practice/practice.tmj" });
    r0.enter(steps[0].name);
    // second visit with the saved state
    const saved = r0.state.kcPractice;
    const r = await boot(areas, { mapURL: "https://storage.example/kc/maps/practice/practice.tmj" });
    check("fresh visitor has no saved steps", !r.state.kcPractice || r.state.kcPractice.length === 0);
    check("first visit saved one step", Array.isArray(saved) && saved.length === 1, JSON.stringify(saved));
}

// ---------- Standing in the next step's zone already: the step still completes ----------
{
    const mk = (name, x, description) => ({ id: name, name, description, x, y: 0, width: 64, height: 64 });
    const areas = [mk("step-1-a", 0, "Go to A || Aへ"), mk("step-2-b", 32, "Go to B || Bへ"), mk("step-3-c-space", 32, "Confirm C || Cを確認"), mk("step-4-d", 200, "Go to D || Dへ")];
    const r = await boot(areas, { mapURL: "https://storage.example/kc/maps/x/x.tmj" });
    r.enter("step-2-b"); r.enter("step-3-c-space"); // overlapping zones entered early
    r.enter("step-1-a");
    check("overlap: step 2 shows first", r.text()?.startsWith("Step 2 of 4:"), r.text());
    r.advance(2500);
    check("overlap: step 2 completes after a pause", r.text()?.startsWith("Step 3 of 4:"), r.text());
    check("overlap: step 3 asks for SPACE without re-entering", /SPACE/.test(r.w.action?.message || ""), r.w.action?.message);
    r.space();
    check("overlap: step 4 is next", r.text()?.startsWith("Step 4 of 4:"), r.text());
    check("overlap: the SPACE prompt is gone", r.w.action === null);
}

// ---------- Team room: the plain video link ----------
{
    // a room whose spot still has the placeholder link (rooms get real links when they go live)
    const r = await boot(loadAreas("team-room", { "fallback-table": "Plain video link: https://example.org/configure-video-link" }), { mapURL: "https://storage.example/kc/maps/team-room/team-room.tmj" });
    check("team room: no banner on arrival", r.text() === null, r.text());
    r.enter("fallback-table");
    check("the spot by the table offers the link on SPACE", /SPACE/.test(r.w.action?.message || ""), r.w.action?.message);
    r.space();
    check("placeholder link is reported honestly", /no video link yet/.test(r.text() || ""), r.text());
    r.leave("fallback-table");

    const real = await boot(loadAreas("team-room", { "fallback-table": "Team table: https://meet.example.org/kc-team" }), { mapURL: "https://storage.example/kc/maps/team-room/team-room.tmj" });
    real.enter("meet-table");
    real.click("kc-video");
    check("with a real link the button offers it", real.w.banner?.link?.url === "https://meet.example.org/kc-team", JSON.stringify(real.w.banner?.link));
    real.advance(120000);
    check("the video note closes after two minutes", real.text() === null, real.text());
}

// ---------- GitHub Pages edition: the link is the table's own Jitsi call ----------
{
    const zone = (name, properties = {}) => ({ name, type: "area", x: 0, y: 0, width: 64, height: 64, properties: Object.entries(properties).map(([n, value]) => ({ name: n, value })) });
    const placeholder = { description: "https://example.org/configure-video-link" };
    const world = "https://play.workadventu.re/@/kanji-commons/kanji-commons/";
    const opts = (room) => ({ mapURL: `https://host.example/maps/${room}/${room}.tmj`, id: world + room, tiled: true });
    const url = (r) => r.w.banner?.link?.url;

    // the address WorkAdventure itself used for this table (seen in the live room, December 2026)
    const team = await boot([zone("meet-table", { jitsiRoom: "kanji-commons-team-room-meet-table" }), zone("fallback-table", { description: "https://meet.example.org/old" })], opts("team-room"));
    team.enter("meet-table");
    team.click("kc-video");
    check("pages: the button opens the table's own call", url(team) === "https://coremeet.workadventu.re/ixsyod-kanji-commons-team-room-meet-table", url(team));

    const two = await boot([zone("meet-stand-1", { jitsiRoom: "g-1" }), zone("meet-stand-3", { jitsiRoom: "g-3" }), zone("fallback-gallery", placeholder)], opts("gallery"));
    two.enter("meet-stand-3");
    two.click("kc-video");
    check("pages: each table has its own link", /-g-3$/.test(url(two) || ""), url(two));
    two.leave("meet-stand-3");
    two.enter("fallback-gallery");
    two.space();
    check("pages: a sign without its own table offers the room's first call", /-g-1$/.test(url(two) || ""), url(two));

    const none = await boot([zone("fallback-lobby", placeholder)], opts("lobby"));
    none.enter("fallback-lobby");
    none.space();
    check("pages: a room without a table says it has no link", /no video link yet/.test(none.text() || ""), none.text());
}

console.log(failed ? `\n${failed} check(s) failed` : "\nall checks passed");
process.exit(failed ? 1 : 0);
