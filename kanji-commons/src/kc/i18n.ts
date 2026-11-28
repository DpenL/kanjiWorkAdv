/// <reference types="@workadventure/iframe-api-typings" />
// Bilingual strings (English / Japanese). Japanese needs a native speaker's check before guests see it.

export type Lang = "en" | "ja";

const STRINGS = {
    en: {
        videoButton: "Video link",
        videoTip: "Join this room's meeting as a plain video call",
        videoBanner: "Sound or picture not working? Join the same meeting as a plain video call.",
        videoOpen: "Open the video call",
        videoMissing: "This room has no video link yet. Ask the host, or set one in this zone's description in the map editor.",
        videoSpace: "Press SPACE for the plain video link",
        langButton: "日本語",
        langTip: "Switch the guide texts to Japanese",
        helpButton: "Help",
        helpBanner: "Walk with the arrow keys, or right-click where you want to go. Lost? The host can find you from the user list.",
        cardButton: "My card",
        cardTip: "Your stamps and practice progress",
        infoSpace: "Press SPACE to read",
        stampGot: "Stamp collected: {name}",
        practiceStep: "Step {n} of {total}: {text}",
        practiceDone: "Practice complete. You're ready for any meeting here. A stamp was added to your card.",
        practiceResume: "Welcome back. You're on step {n} of {total}.",
        practiceRestart: "Start the practice again",
        spaceWhenDone: "Press SPACE when you've done this",
    },
    ja: {
        videoButton: "ビデオ通話リンク",
        videoTip: "この部屋の会議に通常のビデオ通話で参加する",
        videoBanner: "音声や映像がうまく動かないときは、同じ会議に通常のビデオ通話で参加できます。",
        videoOpen: "ビデオ通話を開く",
        videoMissing: "この部屋のビデオ通話リンクはまだ設定されていません。ホストに尋ねるか、マップエディターでこのエリアの説明欄に設定してください。",
        videoSpace: "スペースキーでビデオ通話リンクを表示",
        langButton: "English",
        langTip: "Switch the guide texts to English",
        helpButton: "ヘルプ",
        helpBanner: "矢印キーで歩くか、行きたい場所を右クリックしてください。迷ったときは、ホストがユーザーリストからあなたを見つけられます。",
        cardButton: "マイカード",
        cardTip: "スタンプと練習の進み具合",
        infoSpace: "スペースキーで読む",
        stampGot: "スタンプを獲得しました：{name}",
        practiceStep: "ステップ {n}/{total}：{text}",
        practiceDone: "練習が完了しました。これでどの会議にも参加できます。カードにスタンプを追加しました。",
        practiceResume: "おかえりなさい。いまはステップ {n}/{total} です。",
        practiceRestart: "練習を最初からやり直す",
        spaceWhenDone: "できたらスペースキーを押してください",
    },
} as const;

export type Key = keyof typeof STRINGS.en;

let current: Lang = "en";

export function initLang(): Lang {
    const saved = WA.player.state.kcLang as string | undefined;
    if (saved === "en" || saved === "ja") {
        current = saved;
    } else {
        current = (WA.player.language || "").toLowerCase().startsWith("ja") ? "ja" : "en";
    }
    return current;
}

export function lang(): Lang {
    return current;
}

export function setLang(l: Lang): void {
    current = l;
    WA.player.state.saveVariable("kcLang", l, { persist: true, public: false, scope: "world" });
}

export function t(key: Key, vars: Record<string, string | number> = {}): string {
    let s: string = STRINGS[current][key];
    for (const [k, v] of Object.entries(vars)) {
        s = s.replace(`{${k}}`, String(v));
    }
    return s;
}

/** Texts written as "English || 日本語" in the map editor. Picks the half for the current language. */
export function pick(bilingual: string | undefined): string {
    if (!bilingual) return "";
    const parts = bilingual.split("||").map((p) => p.trim());
    if (parts.length < 2) return parts[0];
    return current === "ja" ? parts[1] : parts[0];
}
