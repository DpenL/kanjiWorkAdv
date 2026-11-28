/// <reference types="@workadventure/iframe-api-typings" />
// WorkAdventure shows one banner at a time: a new banner replaces the last one. The practice guide needs
// its current step to stay on screen, so every other message (a stamp, an info text, the video link) is
// shown as a short "note", and the guide's banner comes back when the note ends.

export interface BannerSpec {
    id: string;
    text: string;
    link?: { url: string; label: string };
    closable?: boolean;
}

let guide: BannerSpec | undefined;
let noteActive = false;
let noteTimer: ReturnType<typeof setTimeout> | undefined;

function open(spec: BannerSpec): void {
    WA.ui.banner.openBanner({
        id: spec.id,
        text: spec.text,
        link: spec.link,
        closable: spec.closable ?? true,
        timeToClose: 0,
    });
}

/** The banner that stays, such as the current practice step. Pass undefined to clear it. */
export function setGuide(spec: BannerSpec | undefined): void {
    guide = spec;
    if (noteActive) return; // it appears when the note ends
    if (spec) {
        open(spec);
    } else {
        WA.ui.banner.closeBanner();
    }
}

export function hasGuide(): boolean {
    return guide !== undefined;
}

/** A short message. After `ms`, or when endNote() is called, the guide banner returns. */
export function showNote(spec: BannerSpec, ms: number): void {
    if (noteTimer) clearTimeout(noteTimer);
    noteActive = true;
    open(spec);
    noteTimer = setTimeout(endNote, ms);
}

export function endNote(): void {
    if (noteTimer) clearTimeout(noteTimer);
    noteTimer = undefined;
    if (!noteActive) return;
    noteActive = false;
    if (guide) {
        open(guide);
    } else {
        WA.ui.banner.closeBanner();
    }
}
