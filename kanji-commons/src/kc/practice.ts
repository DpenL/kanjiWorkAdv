/// <reference types="@workadventure/iframe-api-typings" />
// Guided practice that works solo. Steps are map-editor areas named "step-<n>-<slug>[-space|-video|-card]".
// Each area's description is the instruction, written as "English || 日本語". Anyone can build a new practice
// room in the browser editor by drawing such areas. No code changes needed.
//   plain        -> done when the player walks into the area
//   ...-space    -> walk in, then press SPACE (for "look at the top bar, then confirm" steps).
//                   If the area overlaps an "info-" board, reading that board completes the step.
//   ...-video    -> done when the player opens the plain video link (button or table spot)
//   ...-card     -> done when the player opens "My card"

import { areasWithPrefix, onEnter, onLeave, KcArea } from "./areas";
import { pick, t } from "./i18n";
import { on } from "./bus";
import { addStamp } from "./stamps";
import { setGuide, showNote } from "./banner";

const KEY = "kcPractice";
let steps: KcArea[] = [];
let infoLinked = new Set<string>();
const inside = new Set<string>();
let actionMessage: { remove(): void } | undefined;

function overlaps(a: KcArea, b: KcArea): boolean {
    return a.x < b.x + b.width && b.x < a.x + a.width && a.y < b.y + b.height && b.y < a.y + a.height;
}

function done(): string[] {
    const v = WA.player.state[KEY];
    return Array.isArray(v) ? (v as string[]) : [];
}

function current(): KcArea | undefined {
    const d = done();
    return steps.find((s) => !d.includes(s.name));
}

function kind(s: KcArea): "walk" | "space" | "info" | "video" | "card" {
    if (s.name.endsWith("-video")) return "video";
    if (s.name.endsWith("-card")) return "card";
    if (s.name.endsWith("-space")) return infoLinked.has(s.name) ? "info" : "space";
    return "walk";
}

function clearPrompt(): void {
    actionMessage?.remove();
    actionMessage = undefined;
}

function showCurrent(prefix?: string): void {
    const cur = current();
    if (!cur) return;
    const text = pick(cur.description) || cur.name;
    const line = t("practiceStep", { n: steps.indexOf(cur) + 1, total: steps.length, text });
    setGuide({ id: "kc-practice", text: prefix ? `${prefix} ${line}` : line, closable: false });
    arm(cur);
}

/** If the player already stands in the step's area when it becomes current, the step still has to work. */
function arm(s: KcArea): void {
    if (!inside.has(s.name)) return;
    if (kind(s) === "space") {
        clearPrompt();
        actionMessage = WA.ui.displayActionMessage({ message: t("spaceWhenDone"), callback: () => complete(s.name) });
    } else if (kind(s) === "walk") {
        // Leave the instruction on screen for a moment before moving on.
        setTimeout(() => {
            if (inside.has(s.name)) complete(s.name);
        }, 2500);
    }
}

function complete(name: string): void {
    const cur = current();
    if (!cur || cur.name !== name) return;
    clearPrompt();
    const d = [...done(), name];
    WA.player.state.saveVariable(KEY, d, { persist: true, public: false, scope: "world" });
    if (d.length >= steps.length) {
        // One message for both: the practice is done and its stamp is on the card.
        setGuide(undefined);
        addStamp("practice", undefined, true);
        showNote({ id: "kc-practice", text: t("practiceDone") }, 30000);
    } else {
        showCurrent();
    }
}

export async function initPractice(): Promise<void> {
    const found = await areasWithPrefix("step-");
    steps = found
        .filter((a) => /^step-\d+/.test(a.name))
        .sort((a, b) => parseInt(a.name.split("-")[1], 10) - parseInt(b.name.split("-")[1], 10));
    if (steps.length === 0) return;
    WA.player.state.saveVariable("kcPracticeTotal", steps.length, { persist: true, public: false, scope: "world" });
    const infos = await areasWithPrefix("info-");
    infoLinked = new Set(
        steps.filter((s) => s.name.endsWith("-space") && infos.some((i) => overlaps(i, s))).map((s) => s.name),
    );

    for (const s of steps) {
        const k = kind(s);
        if (k === "video") on("video-opened", () => complete(s.name));
        if (k === "card") on("card-opened", () => complete(s.name));
        if (k === "info") {
            for (const i of infos.filter((i) => overlaps(i, s))) {
                on(`read:${i.name}`, () => complete(s.name));
            }
        }
        onEnter(s.name, () => {
            inside.add(s.name);
            if (current()?.name !== s.name) return;
            if (k === "walk") complete(s.name);
            if (k === "space") arm(s);
        });
        onLeave(s.name, () => {
            inside.delete(s.name);
            if (k === "space") clearPrompt();
        });
    }

    WA.ui.actionBar.addButton({
        id: "kc-practice-restart",
        label: t("practiceRestart"),
        location: "appsMenu",
        callback: () => {
            WA.player.state.saveVariable(KEY, [], { persist: true, public: false, scope: "world" });
            showCurrent();
        },
    });

    const cur = current();
    if (cur && steps.indexOf(cur) > 0) {
        showCurrent(t("practiceResume", { n: steps.indexOf(cur) + 1, total: steps.length }));
    } else {
        showCurrent();
    }
}

export function refreshPractice(): void {
    if (steps.length && current()) showCurrent();
}
