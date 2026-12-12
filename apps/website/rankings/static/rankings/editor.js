(() => {
    const dialog = document.querySelector("#ranking-editor");
    const form = dialog.querySelector("form");
    const status = dialog.querySelector('[role="alert"]');
    let dirty = false;
    let saving = false;
    let controller;

    async function request(save) {
        const signal = controller.signal;
        status.hidden = save;
        status.textContent = "Loading…";
        saving = save;
        const submit = form.querySelector('[type="submit"]');
        if (submit) submit.disabled = true;
        try {
            const response = await fetch(form.action, {
                method: save ? "POST" : "GET",
                body: save ? new FormData(form) : undefined,
                headers: {"X-Ranking-Dialog": "1"},
                redirect: "error",
                signal,
            });
            if (save && response.status === 204) {
                location.reload();
                return;
            }
            const html = await response.text();
            if (signal.aborted) return;
            if (!response.ok || !html.includes("data-ranking-fields")) throw new Error();
            status.hidden = true;
            form.innerHTML = html;
            form.querySelector(".errors input, .errors select, .errors textarea")?.focus();
        } catch {
            if (signal.aborted) return;
            status.textContent = save ? "Could not confirm the save. Check the table before retrying." : "Could not load this table. Refresh and try again.";
            status.hidden = false;
            if (submit) submit.disabled = false;
        } finally {
            if (!signal.aborted) saving = false;
        }
    }

    document.querySelector("#result_list")?.addEventListener("click", event => {
        const link = event.target.closest(".field-board a");
        if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button) return;
        event.preventDefault();
        controller = new AbortController();
        dirty = false;
        form.replaceChildren();
        form.action = link.href;
        dialog.querySelector("h2").textContent = link.textContent.trim();
        dialog.showModal();
        request(false);
    });
    form.addEventListener("input", () => { dirty = true; });
    form.addEventListener("submit", event => {
        event.preventDefault();
        if (!saving) request(true);
    });
    function close() {
        if (saving || (dirty && !confirm("Discard unsaved changes?"))) return;
        controller.abort();
        dialog.close();
    }
    dialog.addEventListener("cancel", event => { event.preventDefault(); close(); });
    dialog.addEventListener("click", event => { if (event.target.closest("[data-close]")) close(); });
})();
