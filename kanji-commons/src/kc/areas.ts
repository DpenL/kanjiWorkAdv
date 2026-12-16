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
    /** Name of the table's Jitsi call (GitHub Pages edition only). */
    jitsiRoom?: string;
}

let cache: KcArea[] | undefined;
// On a map loaded from a plain web host (the GitHub Pages edition) there is no map editor: the zones are
// Tiled "area" objects, with their settings in a "description" property. Then events come from WA.room.area.
let tiledMode = false;

async function tiledAreas(): Promise<KcArea[]> {
    const map = (await WA.room.getTiledMap()) as unknown as {
        layers: { type: string; objects?: { name: string; type?: string; class?: string; x: number; y: number; width: number; height: number; properties?: { name: string; value: unknown }[] }[] }[];
    };
    const out: KcArea[] = [];
    for (const layer of map.layers || []) {
        if (layer.type !== "objectgroup") continue;
        for (const o of layer.objects || []) {
            if ((o.type || o.class) !== "area" || !o.name) continue;
            const d = (o.properties || []).find((p) => p.name === "description");
            const j = (o.properties || []).find((p) => p.name === "jitsiRoom");
            out.push({ name: o.name, description: String(d?.value ?? ""), x: o.x, y: o.y, width: o.width, height: o.height, jitsiRoom: j ? String(j.value) : undefined });
        }
    }
    return out;
}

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
    if (cache.length === 0) {
        try {
            const tiled = await tiledAreas();
            if (tiled.length) {
                cache = tiled;
                tiledMode = true;
            }
        } catch (e) {
            console.warn("[kc] could not read Tiled areas", e);
        }
    }
    return cache;
}

export async function areasWithPrefix(prefix: string): Promise<KcArea[]> {
    return (await listAreas()).filter((a) => a.name.startsWith(prefix));
}

export function onEnter(name: string, fn: () => void): void {
    (tiledMode ? WA.room.area.onEnter(name) : WA.mapEditor.area.onEnter(name)).subscribe(() => fn());
}

export function onLeave(name: string, fn: () => void): void {
    (tiledMode ? WA.room.area.onLeave(name) : WA.mapEditor.area.onLeave(name)).subscribe(() => fn());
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
