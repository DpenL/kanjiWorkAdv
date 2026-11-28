/// <reference types="@workadventure/iframe-api-typings" />
// Finds map-editor (WAM) areas by naming convention, so rooms need no per-room script config.
// Area descriptions double as settings that admins can edit in WorkAdventure's in-browser editor.

export interface KcArea {
    name: string;
    description: string;
    x: number;
    y: number;
    width: number;
    height: number;
}

let cache: KcArea[] | undefined;

export async function listAreas(): Promise<KcArea[]> {
    if (cache) return cache;
    try {
        const all = await WA.mapEditor.area.list();
        cache = all.map((a) => ({
            name: a.name || "",
            description: a.description || "",
            x: a.x,
            y: a.y,
            width: a.width,
            height: a.height,
        }));
    } catch (e) {
        console.warn("[kc] could not list map-editor areas", e);
        cache = [];
    }
    return cache;
}

export async function areasWithPrefix(prefix: string): Promise<KcArea[]> {
    return (await listAreas()).filter((a) => a.name.startsWith(prefix));
}

export function onEnter(name: string, fn: () => void): void {
    WA.mapEditor.area.onEnter(name).subscribe(() => fn());
}

export function onLeave(name: string, fn: () => void): void {
    WA.mapEditor.area.onLeave(name).subscribe(() => fn());
}

/** First http(s) URL in a text, or undefined. */
export function firstUrl(text: string | undefined): string | undefined {
    const m = (text || "").match(/https?:\/\/[^\s|]+/);
    return m ? m[0] : undefined;
}

/** Name suffix after the prefix: "fallback-table" -> "table". */
export function suffix(name: string, prefix: string): string {
    return name.slice(prefix.length);
}
