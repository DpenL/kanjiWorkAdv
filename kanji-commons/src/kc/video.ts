/// <reference types="@workadventure/iframe-api-typings" />
// The plain video fallback. The team once couldn't find the plain video link when bandwidth was poor,
// so it is reachable three ways: a top-bar button, a marked spot next to each table, and the Help text.
// The link itself lives in the description of each "fallback-<id>" area, so a room admin can change it
// in the in-browser map editor without a new upload.

import { areasWithPrefix, firstUrl, onEnter, onLeave, suffix } from "./areas";
import { t } from "./i18n";
import { emit } from "./bus";
import { hasGuide, showNote } from "./banner";

let currentMeeting: string | undefined;
let links: Record<string, string> = {};
let defaultLink: string | undefined;
let actionMessage: { remove(): void } | undefined;

export async function initVideo(): Promise<void> {
    const fallbacks = await areasWithPrefix("fallback-");
    const meetings = await areasWithPrefix("meet-");
    if (fallbacks.length === 0 && meetings.length === 0) return;

    for (const a of fallbacks) {
        const id = suffix(a.name, "fallback-");
        const url = firstUrl(a.description);
        if (url) {
            links[id] = url;
            defaultLink = defaultLink || url;
        }
        onEnter(a.name, () => {
            actionMessage = WA.ui.displayActionMessage({
                message: t("videoSpace"),
                callback: () => showVideoBanner(id),
            });
        });
        onLeave(a.name, () => {
            actionMessage?.remove();
            actionMessage = undefined;
        });
    }

    // Remember which table the player sits at, so the button offers that table's link.
    for (const m of meetings) {
        const id = suffix(m.name, "meet-");
        onEnter(m.name, () => (currentMeeting = id));
        onLeave(m.name, () => {
            if (currentMeeting === id) currentMeeting = undefined;
        });
    }

    addVideoButton();
}

export function addVideoButton(): void {
    WA.ui.actionBar.removeButton("kc-video");
    WA.ui.actionBar.addButton({
        id: "kc-video",
        label: t("videoButton"),
        toolTip: t("videoTip"),
        location: "top",
        callback: () => showVideoBanner(currentMeeting),
    });
}

export function showVideoBanner(id?: string): void {
    const url = (id && links[id]) || defaultLink;
    // During a guided practice the note is short, so the next step shows soon after.
    const ms = hasGuide() ? 10000 : 120000;
    if (!url || url.includes("example.org/configure")) {
        showNote({ id: "kc-video", text: t("videoMissing") }, hasGuide() ? 10000 : 20000);
    } else {
        showNote({ id: "kc-video", text: t("videoBanner"), link: { url, label: t("videoOpen") } }, ms);
    }
    emit("video-opened");
}
