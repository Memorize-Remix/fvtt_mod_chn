// DAS 的模块页签、搜索分组和自制内容简介直接取自清单。仅替换设置窗口中的显示文本。
Hooks.on("renderDasSettingsApp", (app, html) => {
    if (game.i18n.lang !== "cn" || app.id !== "das-settings") return;
    const titles = new Map();
    for (const span of html.querySelectorAll(".das-settings__module[data-module] > span")) {
        const key = `ZZZ_MOD_CHN.DAS.titles.${span.parentElement.dataset.module}`;
        if (!game.i18n.has(key)) continue;
        const title = game.i18n.localize(key);
        titles.set(span.textContent, title);
        span.textContent = title;
    }
    for (const heading of html.querySelectorAll(".das-settings__group")) {
        const text = heading.lastChild;
        if (text?.nodeType !== Node.TEXT_NODE) continue;
        text.data = text.data.replace(/^(\s*)(.+?)(?= › )/, (original, spaces, title) =>
            titles.has(title) ? spaces + titles.get(title) : original);
    }
    const about = html.querySelector(".das-settings__about");
    if (about && html.querySelector('.das-settings__module.on[data-module="darsh-homebrew"]')) {
        about.textContent = game.i18n.localize("ZZZ_MOD_CHN.DAS.homebrew");
    }
});
