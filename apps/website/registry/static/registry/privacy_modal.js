(() => {
    "use strict";
    const dialog = document.querySelector("[data-privacy-dialog]");
    if (!dialog || typeof dialog.showModal !== "function") return;
    let trigger = null;
    let pushed = false;
    let syncing = false;
    const privacyPath = dialog.dataset.privacyUrl;
    const homePath = dialog.dataset.homeUrl;
    const show = () => {
        if (dialog.open) dialog.close();
        dialog.showModal();
        dialog.querySelector(".privacy-modal-content").scrollTop = 0;
    };
    if (dialog.hasAttribute("data-privacy-auto-open")) {
        dialog.removeAttribute("open");
        show();
    }
    document.addEventListener("click", (event) => {
        const link = event.target.closest("a[data-privacy-modal]");
        if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button !== 0) return;
        event.preventDefault();
        trigger = link;
        if (location.pathname !== privacyPath) {
            history.pushState({...history.state, privacyModal: true}, "", privacyPath);
            pushed = true;
        }
        show();
    }, true);
    dialog.querySelectorAll("[data-privacy-close]").forEach(link => link.addEventListener("click", event => {
        event.preventDefault();
        dialog.close();
    }));
    dialog.addEventListener("click", event => { if (event.target === dialog) dialog.close(); });
    dialog.addEventListener("close", () => {
        if (!syncing && location.pathname === privacyPath) {
            if (pushed) history.back();
            else history.replaceState(history.state, "", homePath);
        }
        trigger?.focus();
    });
    window.addEventListener("popstate", (event) => {
        if (!dialog.open && location.pathname !== privacyPath) return;
        event.stopImmediatePropagation();
        syncing = true;
        if (location.pathname === privacyPath) {
            if (!dialog.open) show();
        } else if (dialog.open) dialog.close();
        // close events are queued, so keep the guard through that event.
        setTimeout(() => { syncing = false; }, 0);
    }, true);
})();
