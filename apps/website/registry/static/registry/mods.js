window.RatRacePages.register((pageSignal) => {
    let openRuling;
    const positionRuling = () => {
        if (!openRuling?.panel.matches(":popover-open")) return false;
        const {button, panel} = openRuling;
        const anchor = button.getBoundingClientRect();
        const viewportWidth = document.documentElement.clientWidth;
        const viewportHeight = document.documentElement.clientHeight;
        if (anchor.bottom <= 0 || anchor.top >= viewportHeight) {
            panel.hidePopover();
            return false;
        }
        const gap = 8;
        const below = Math.max(0, viewportHeight - anchor.bottom - 2 * gap);
        const above = Math.max(0, anchor.top - 2 * gap);
        const flip = below < panel.scrollHeight + 2 && above > below;
        panel.style.maxHeight = `${Math.min(viewportHeight * .7, 384, flip ? above : below)}px`;
        const size = panel.getBoundingClientRect();
        const left = Math.min(viewportWidth - size.width - gap, Math.max(gap, anchor.left));
        panel.style.left = `${left}px`;
        panel.style.top = `${flip ? anchor.top - gap - size.height : anchor.bottom + gap}px`;
        return true;
    };
    document.addEventListener("beforetoggle", (event) => {
        const panel = event.target;
        if (event.newState !== "open" || !panel.matches?.(".mod-ruling-popover")) return;
        panel.classList.add("is-positioning");
    }, {capture: true, signal: pageSignal});
    document.addEventListener("toggle", (event) => {
        const panel = event.target;
        if (!panel.matches?.(".mod-ruling-popover")) return;
        if (event.newState === "open") {
            const button = panel.parentElement.querySelector(".mod-ruling-info");
            openRuling = {button, panel};
            if (positionRuling()) {
                panel.classList.remove("is-positioning");
                panel.querySelector(".mod-ruling-close")?.focus({preventScroll: true});
            }
        } else if (openRuling?.panel === panel) {
            openRuling = null;
        }
    }, {capture: true, signal: pageSignal});
    window.addEventListener("resize", positionRuling, {signal: pageSignal});
    document.addEventListener("scroll", positionRuling, {capture: true, signal: pageSignal});

    const filters = document.querySelector("[data-mod-filters]");
    if (filters) {
        const categoryCount = filters.querySelector("[data-category-count]");
        const clearCategories = filters.querySelector("[data-clear-mod-categories]");
        const filterResults = document.querySelector("[data-mod-filter-results]");
        const resultActions = document.querySelector("[data-mod-result-actions]");
        let pending;
        const refresh = async () => {
            pending?.abort();
            const request = new AbortController();
            pending = request;
            const params = new URLSearchParams(new FormData(filters));
            const url = new URL(filters.action);
            url.search = params;
            categoryCount.textContent = params.getAll("category").length;
            filterResults.setAttribute("aria-busy", "true");
            try {
                const response = await fetch(url, {signal: request.signal});
                if (!response.ok) throw new Error("Mods request failed");
                const html = new DOMParser().parseFromString(await response.text(), "text/html");
                if (pending !== request || request.signal.aborted) return;
                const replacement = html.querySelector("[data-mod-filter-results]");
                const replacementActions = html.querySelector("[data-mod-result-actions]");
                if (!replacement || !replacementActions) throw new Error("Mods results unavailable");
                openRuling?.panel.hidePopover();
                filterResults.replaceChildren(...replacement.childNodes);
                resultActions.replaceChildren(...replacementActions.childNodes);
                clearCategories.href = html.querySelector("[data-clear-mod-categories]").getAttribute("href");
                if (url.href !== location.href) {
                    history.replaceState({...history.state, pageScroll: [scrollX, scrollY]}, "", location.href);
                    history.pushState({...history.state}, "", url);
                }
            } catch {
                if (!request.signal.aborted) location.assign(url);
            } finally {
                if (pending === request) {
                    pending = null;
                    filterResults.removeAttribute("aria-busy");
                }
            }
        };
        filters.addEventListener("change", (event) => {
            if (event.target.matches('[name="ruling"], [name="category"]')) refresh();
        }, {signal: pageSignal});
        filters.addEventListener("submit", (event) => {
            event.preventDefault();
            refresh();
        }, {signal: pageSignal});
        clearCategories.addEventListener("click", (event) => {
            if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
            event.preventDefault();
            filters.querySelectorAll('[name="category"]:checked').forEach((box) => { box.checked = false; });
            refresh();
        }, {signal: pageSignal});
        pageSignal.addEventListener("abort", () => pending?.abort(), {once: true});
        window.addEventListener("popstate", () => pending?.abort(), {signal: pageSignal});
    }

    const connectDialog = (dialogSelector, openSelector, closeSelector) => {
        const dialog = document.querySelector(dialogSelector);
        if (!dialog) return;
        const fitViewport = () => {
            const viewport = window.visualViewport;
            dialog.style.setProperty("--mod-viewport-height", `${viewport?.height || window.innerHeight}px`);
            dialog.style.setProperty("--mod-viewport-top", `${viewport?.offsetTop || 0}px`);
        };
        fitViewport();
        window.visualViewport?.addEventListener("resize", fitViewport, {signal: pageSignal});
        window.visualViewport?.addEventListener("scroll", fitViewport, {signal: pageSignal});
        window.addEventListener("resize", fitViewport, {signal: pageSignal});
        document.querySelectorAll(openSelector).forEach((button) => {
            button.addEventListener("click", () => dialog.showModal());
        });
        dialog.querySelectorAll(closeSelector).forEach((button) => {
            button.addEventListener("click", () => dialog.close());
        });
        dialog.addEventListener("click", (event) => {
            if (event.target === dialog) dialog.close();
        });
        if (dialog.hasAttribute("data-open-on-load")) dialog.showModal();
    };

    connectDialog("[data-mod-submit-dialog]", "[data-mod-submit-open]", "[data-mod-submit-close]");
    if (window.location.hash === "#submit-mod") {
        const submissionDialog = document.querySelector("[data-mod-submit-dialog]");
        if (submissionDialog && !submissionDialog.open) submissionDialog.showModal();
    }
    connectDialog("[data-mod-rules-dialog]", "[data-mod-rules-open]", "[data-mod-rules-close]");

    const form = document.querySelector("[data-mod-review-form]");
    if (!form) return;
    const reason = form.querySelector('[name="reason"]');
    let dismissReasonToast = () => {};
    const clearReasonError = () => {
        dismissReasonToast();
        reason.removeAttribute("aria-invalid");
        reason.closest(".field").classList.remove("has-error");
    };
    reason.addEventListener("input", () => {
        if (reason.value.trim()) clearReasonError();
    }, {signal: pageSignal});
    form.addEventListener("submit", (event) => {
        if (reason.value.trim()) return;
        event.preventDefault();
        reason.setAttribute("aria-invalid", "true");
        reason.closest(".field").classList.add("has-error");
        reason.focus();
        dismissReasonToast = window.RatRaceToast.show({
            message: "Please enter a reason.", type: "error", signal: pageSignal,
        });
    }, {signal: pageSignal});
    const search = form.querySelector("[data-workshop-search]");
    const selectedId = form.querySelector('[name="workshop_id"]');
    const results = form.querySelector("[data-workshop-results]");
    const selection = form.querySelector("[data-workshop-selection]");
    const status = form.querySelector("[data-workshop-status]");
    const submit = form.querySelector("[data-mod-review-submit]");
    const initialWorkshopId = selectedId.value;
    const initialChoices = document.getElementById("workshop-initial-mod-ids");
    const restoreChoices = new Set(initialChoices ? JSON.parse(initialChoices.textContent) : []);
    let timer;
    pageSignal.addEventListener("abort", () => clearTimeout(timer), {once: true});
    let requestNumber = 0;

    const setStatus = (message = "", error = false) => {
        status.textContent = message;
        status.classList.toggle("field-validation-error", Boolean(message) && error);
        search.closest(".field")?.classList.toggle("field-error", Boolean(message) && error);
        if (error) search.setAttribute("aria-invalid", "true");
        else search.removeAttribute("aria-invalid");
    };

    const clearSelection = () => {
        selectedId.value = "";
        selection.hidden = true;
        selection.replaceChildren();
        submit.disabled = true;
    };

    const chooseItem = (item) => {
        results.replaceChildren();
        selectedId.value = item.workshop_id;
        search.value = item.title;
        selection.hidden = false;
        const image = document.createElement("img");
        image.alt = "";
        if (item.preview_url) image.src = item.preview_url;
        else image.hidden = true;
        const copy = document.createElement("div");
        const title = document.createElement("strong");
        title.textContent = item.title;
        const details = document.createElement("small");
        details.textContent = `Workshop ID: ${item.workshop_id}`;
        copy.append(title, details);
        selection.replaceChildren(image, copy);
        submit.disabled = true;
        if (item.declaration_error || !item.mod_ids?.length) {
            const message = document.createElement("p");
            message.className = "mod-id-unavailable";
            message.setAttribute("role", "alert");
            message.textContent = item.declaration_error || "No Mod ID was found in the Steam description footer. Ask the uploader to add one, then search again.";
            selection.append(message);
            setStatus();
            return;
        }
        const fieldset = document.createElement("fieldset");
        fieldset.className = "mod-id-choices";
        const legend = document.createElement("legend");
        legend.className = "visually-hidden";
        legend.textContent = "Mod IDs to review";
        const heading = document.createElement("div");
        heading.className = "mod-id-choices-heading";
        const caption = document.createElement("strong");
        caption.setAttribute("aria-hidden", "true");
        caption.textContent = legend.textContent;
        heading.append(caption);
        fieldset.append(legend, heading);
        const choices = [];
        item.mod_ids.forEach((id) => {
            const label = document.createElement("label");
            const input = document.createElement("input");
            input.type = "checkbox";
            input.name = "mod_ids";
            input.value = id;
            const ruling = Object.hasOwn(item.reviewed_ids || {}, id) ? item.reviewed_ids[id] : "";
            input.disabled = Boolean(ruling);
            input.checked = !ruling && item.workshop_id === initialWorkshopId && restoreChoices.has(id);
            const text = document.createElement("span");
            text.textContent = ruling ? `${id} · ${ruling}` : id;
            label.append(input, text);
            fieldset.append(label);
            if (!ruling) choices.push(input);
        });
        if (choices.length === 1) {
            choices[0].checked = true;
            legend.textContent = "Mod ID to review";
            caption.textContent = legend.textContent;
        }
        restoreChoices.clear();
        let selectAll;
        const updateSubmit = () => {
            submit.disabled = !choices.some((input) => input.checked);
            if (selectAll) selectAll.textContent = choices.every((input) => input.checked) ? "Clear selection" : "Select all";
        };
        if (choices.length > 1) {
            selectAll = document.createElement("button");
            selectAll.type = "button";
            selectAll.className = "dashboard-header-action mod-id-bulk-action";
            selectAll.addEventListener("click", () => {
                const checked = !choices.every((input) => input.checked);
                choices.forEach((input) => { input.checked = checked; });
                updateSubmit();
            });
            heading.append(selectAll);
        }
        fieldset.addEventListener("change", updateSubmit);
        selection.append(fieldset);
        if (!choices.length) {
            const message = document.createElement("p");
            message.className = "mod-id-unavailable";
            message.setAttribute("role", "status");
            message.textContent = "All declared Mod IDs already have a review or ruling.";
            fieldset.append(message);
        }
        setStatus();
        updateSubmit();
    };

    const renderResults = (items) => {
        results.replaceChildren();
        items.forEach((item) => {
            const option = document.createElement("button");
            option.type = "button";
            option.className = "mod-workshop-result";
            option.setAttribute("role", "option");
            const image = document.createElement("img");
            image.src = item.preview_url || "";
            image.alt = "";
            if (!item.preview_url) image.hidden = true;
            const copy = document.createElement("span");
            const title = document.createElement("strong");
            title.textContent = item.title;
            const details = document.createElement("small");
            details.textContent = `Workshop ID: ${item.workshop_id}`;
            copy.append(title, details);
            option.append(image, copy);
            option.addEventListener("click", () => lookup(item.workshop_id));
            results.appendChild(option);
        });
    };

    const lookup = async (exactId) => {
        const query = exactId || search.value.trim();
        clearSelection();
        results.replaceChildren();
        if (query.length < 3) {
            setStatus();
            return;
        }
        const currentRequest = ++requestNumber;
        setStatus("Searching Steam Workshop...");
        try {
            const response = await fetch(`${form.dataset.workshopLookupUrl}?q=${encodeURIComponent(query)}`, {
                headers: {"X-Requested-With": "XMLHttpRequest"},
            });
            const payload = await response.json();
            if (currentRequest !== requestNumber) return;
            if (!response.ok) {
                setStatus(payload.error || "Steam Workshop search failed.", true);
                return;
            }
            if (!payload.results.length) {
                setStatus("No matching Project Zomboid Workshop mods found.", true);
                return;
            }
            setStatus();
            if (payload.results.length === 1 && (/^\d{6,20}$/.test(query) || /steamcommunity\.com/i.test(query))) {
                chooseItem(payload.results[0]);
                return;
            }
            renderResults(payload.results);
        } catch (_error) {
            if (currentRequest === requestNumber) setStatus("Steam Workshop search failed. Please try again.", true);
        }
    };

    search.addEventListener("input", () => {
        restoreChoices.clear();
        requestNumber += 1;
        clearTimeout(timer);
        clearSelection();
        results.replaceChildren();
        setStatus();
        timer = setTimeout(lookup, 400);
    });
    if (search.value.trim()) lookup();
});
