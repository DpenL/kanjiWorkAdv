/// <reference types="@workadventure/iframe-api-typings" />
// Shared script for every Kanji Commons room. Each feature switches itself on only when the map
// has areas that use it (meet-/fallback-, info-, stamp-, step-), so one script serves all rooms.

import { initLang, lang, setLang, t } from "./kc/i18n";
import { initVideo, addVideoButton } from "./kc/video";
import { initInfo } from "./kc/info";
import { initStamps, openCard } from "./kc/stamps";
import { initPractice, refreshPractice } from "./kc/practice";
import { showNote } from "./kc/banner";

function addMenuButtons(): void {
    WA.ui.actionBar.removeButton("kc-lang");
    WA.ui.actionBar.addButton({
        id: "kc-lang",
        label: t("langButton"),
        toolTip: t("langTip"),
        location: "appsMenu",
        callback: () => {
            setLang(lang() === "ja" ? "en" : "ja");
            relabel();
        },
    });
    WA.ui.actionBar.removeButton("kc-help");
    WA.ui.actionBar.addButton({
        id: "kc-help",
        label: t("helpButton"),
        location: "appsMenu",
        callback: () => showNote({ id: "kc-help", text: t("helpBanner") }, 20000),
    });
}

function relabel(): void {
    addMenuButtons();
    addVideoButton();
    WA.ui.actionBar.removeButton("kc-card");
    WA.ui.actionBar.addButton({
        id: "kc-card",
        label: t("cardButton"),
        toolTip: t("cardTip"),
        location: "appsMenu",
        callback: openCard,
    });
    refreshPractice();
}

WA.onInit()
    .then(async () => {
        initLang();
        addMenuButtons();
        await initVideo();
        await initInfo();
        await initStamps();
        await initPractice();
        relabel();
        console.info("[kc] room script ready");
    })
    .catch((e) => console.error("[kc] init failed", e));

export {};
