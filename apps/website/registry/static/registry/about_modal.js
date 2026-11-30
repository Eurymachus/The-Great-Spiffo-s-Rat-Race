(() => {
    "use strict";
    const dialog = document.querySelector("[data-about-dialog]");
    if (!dialog || typeof dialog.showModal !== "function") return;
    let trigger = null;
    const direct = dialog.hasAttribute("data-about-auto-open");
    if (direct) {
        dialog.removeAttribute("open");
        dialog.showModal();
    }
    document.addEventListener("click", event => {
        const link = event.target.closest("a[data-about-modal]");
        if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button !== 0) return;
        event.preventDefault();
        trigger = link;
        if (!dialog.open) dialog.showModal();
    }, true);
    dialog.querySelectorAll("[data-about-close]").forEach(link => link.addEventListener("click", event => {
        if (direct) return;
        event.preventDefault();
        dialog.close();
    }));
    dialog.addEventListener("click", event => { if (event.target === dialog) dialog.close(); });
    dialog.addEventListener("close", () => {
        if (direct) location.assign(dialog.querySelector("[data-about-close]").href);
        else trigger?.focus();
    });
})();
