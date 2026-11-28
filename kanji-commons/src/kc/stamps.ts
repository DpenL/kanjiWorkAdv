/// <reference types="@workadventure/iframe-api-typings" />
// Stamp card for events and recurring groups: "stamp-<id>" areas award a stamp once per player.
// Stamps are saved per player across the world, and the card shows them as a page in a side panel.
// The area description can hold a display name, written as "English || 日本語".

import { areasWithPrefix, onEnter, suffix } from "./areas";
import { lang, pick, t } from "./i18n";
import { emit } from "./bus";
import { showNote } from "./banner";

const KEY = "kcStamps";

export function stamps(): string[] {
    const v = WA.player.state[KEY];
    return Array.isArray(v) ? (v as string[]) : [];
}

export function addStamp(id: string, label?: string, quiet = false): boolean {
    const have = stamps();
    if (have.includes(id)) return false;
    WA.player.state.saveVariable(KEY, [...have, id], { persist: true, public: false, scope: "world" });
    if (!quiet) {
        showNote({ id: "kc-stamp", text: t("stampGot", { name: label || id }) }, 6000);
    }
    return true;
}

export async function initStamps(): Promise<void> {
    for (const a of await areasWithPrefix("stamp-")) {
        const id = suffix(a.name, "stamp-");
        onEnter(a.name, () => addStamp(id, pick(a.description) || id));
    }
}

export function openCard(): void {
    const practice = WA.player.state.kcPractice as string[] | undefined;
    const url = new URL("../../kc/card.html", WA.room.mapURL);
    url.searchParams.set("lang", lang());
    url.searchParams.set("stamps", stamps().join(","));
    url.searchParams.set("practice", Array.isArray(practice) ? String(practice.length) : "0");
    url.searchParams.set("total", String(WA.player.state.kcPracticeTotal || 0));
    WA.ui.modal.openModal({
        title: t("cardButton"),
        src: url.toString(),
        allow: null,
        allowApi: false,
        allowFullScreen: false,
        closable: true,
        position: "right",
    });
    emit("card-opened");
}
