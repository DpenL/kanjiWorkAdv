/// <reference types="@workadventure/iframe-api-typings" />
// "info-<id>" areas: walk up, press SPACE, read a short text. The text is the area's description in the
// map editor, written as "English || 日本語", so room owners can edit it without code.

import { areasWithPrefix, firstUrl, onEnter, onLeave } from "./areas";
import { pick, t } from "./i18n";
import { emit } from "./bus";
import { endNote, showNote } from "./banner";

let actionMessage: { remove(): void } | undefined;

export async function initInfo(): Promise<void> {
    for (const a of await areasWithPrefix("info-")) {
        const text = a.description;
        if (!text) continue;
        onEnter(a.name, () => {
            actionMessage = WA.ui.displayActionMessage({
                message: t("infoSpace"),
                callback: () => showInfo(a.name, text),
            });
        });
        onLeave(a.name, () => {
            actionMessage?.remove();
            actionMessage = undefined;
            endNote();
        });
    }
}

function showInfo(name: string, text: string): void {
    const body = pick(text).replace(/https?:\/\/[^\s|]+/g, "").trim();
    const url = firstUrl(pick(text));
    showNote(
        {
            id: "kc-info",
            text: body,
            link: url ? { url, label: url.replace(/^https?:\/\//, "").slice(0, 40) } : undefined,
        },
        60000,
    );
    emit(`read:${name}`);
}
