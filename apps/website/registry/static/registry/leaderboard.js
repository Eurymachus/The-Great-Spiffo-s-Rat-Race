window.RatRacePages.register((pageSignal) => {
    "use strict";

    let activeTrigger = null;
    const openDialog = (dialog, trigger) => {
        if (!dialog || typeof dialog.showModal !== "function") return;
        activeTrigger = trigger;
        dialog.showModal();
    };
    const prepareDialog = (dialog, closeSelector) => {
        dialog.querySelector(closeSelector)?.addEventListener("click", () => dialog.close());
        dialog.addEventListener("click", (event) => {
            if (event.target === dialog) dialog.close();
        });
        dialog.addEventListener("close", () => activeTrigger?.focus());
    };

    const initialSortKeys = {
        weighted_completion: "progress",
        kills: "kills",
        outposts: "outposts",
        skills: "skills",
        verified_at: "verified",
        source_rank: "rank",
    };
    const textCollator = new Intl.Collator(undefined, {
        numeric: true,
        sensitivity: "base",
    });

    const tables = new Map();
    document.querySelectorAll("[data-sortable-ranking]").forEach((table) => {
        const tbody = table.tBodies[0];
        const headers = [...table.querySelectorAll("thead th[data-sort-key]")];
        if (!tbody || !headers.length) return;

        const rows = [...tbody.rows];
        const originalOrder = new Map(rows.map((row, index) => [row, index]));

        const initialKey = initialSortKeys[table.dataset.initialSort];
        let activeKey = headers.some((header) => header.dataset.sortKey === initialKey) ? initialKey : "rank";
        let activeDirection = activeKey === "rank" ? "ascending" : "descending";

        const updateHeaderState = () => {
            headers.forEach((header) => {
                const isActive = header.dataset.sortKey === activeKey;
                header.setAttribute("aria-sort", isActive ? activeDirection : "none");
                const button = header.querySelector(".managed-ranking-sort");
                if (button) {
                    const directionLabel = isActive && activeDirection === "ascending"
                        ? "descending"
                        : "ascending";
                    button.title = `Sort ${directionLabel}`;
                }
            });
        };

        const sortRows = (header, directionName) => {
            activeKey = header.dataset.sortKey;
            activeDirection = directionName;
            const type = header.dataset.sortType;
            const columnIndex = header.cellIndex;
            const direction = activeDirection === "ascending" ? 1 : -1;
            rows.sort((leftRow, rightRow) => {
                const leftValue = leftRow.cells[columnIndex]?.dataset.sortValue || "";
                const rightValue = rightRow.cells[columnIndex]?.dataset.sortValue || "";
                const comparison = type === "number"
                    ? (Number(leftValue) || 0) - (Number(rightValue) || 0)
                    : textCollator.compare(leftValue, rightValue);
                if (comparison !== 0) return comparison * direction;
                return originalOrder.get(leftRow) - originalOrder.get(rightRow);
            });

            rows.forEach((row) => {
                tbody.append(row);
            });
            updateHeaderState();
        };

        tables.set(table, {headers, rows, sortRows});
        headers.forEach((header) => {
            header.querySelector(".managed-ranking-sort")?.addEventListener("click", () => {
                const key = header.dataset.sortKey;
                const direction = activeKey === key
                    ? (activeDirection === "ascending" ? "descending" : "ascending")
                    : (header.dataset.sortType === "text" ? "ascending" : "descending");
                sortRows(header, direction);
                table.dispatchEvent(new CustomEvent("ranking:sorted", {
                    bubbles: true, detail: {key, direction},
                }));
            });
        });
        updateHeaderState();
    });

    document.querySelectorAll("[data-mode-rankings]").forEach((board) => {
        const toolbar = board.querySelector("[data-ranking-toolbar]");
        const search = board.querySelector("[data-ranking-search]");
        const pageSize = board.querySelector("[data-ranking-page-size]");
        const storageKey = "rat-race-ranking-page-size";
        try {
            const saved = localStorage.getItem(storageKey);
            if ([...pageSize.options].some((option) => option.value === saved)) pageSize.value = saved;
        } catch {
            // The table remains usable when storage is blocked.
        }

        const panels = [...board.querySelectorAll('[role="tabpanel"]')].map((panel) => {
            const table = panel.querySelector("[data-sortable-ranking]");
            return {
                table, ...tables.get(table), pageNumber: 1,
                message: panel.querySelector("[data-ranking-message]"),
                footer: panel.querySelector("[data-ranking-footer]"),
                summary: panel.querySelector("[data-ranking-summary]"),
                pagination: panel.querySelector("[data-ranking-pagination]"),
            };
        });

        const renderPage = (panel, restoreFocus = null) => {
            const query = search.value.trim().toLocaleLowerCase();
            const matches = panel.rows.filter((row) =>
                row.dataset.rankingNames.toLocaleLowerCase().includes(query));
            const size = Number(pageSize.value) || Math.max(matches.length, 1);
            const pageCount = Math.max(1, Math.ceil(matches.length / size));
            panel.pageNumber = Math.min(panel.pageNumber, pageCount);
            const start = (panel.pageNumber - 1) * size;
            const visible = new Set(matches.slice(start, start + size));
            panel.rows.forEach((row) => { row.hidden = !visible.has(row); });
            panel.message.hidden = !!matches.length;
            panel.message.rows[0].cells[0].textContent = panel.rows.length
                ? "No racers match your search." : "No eligible records yet.";
            panel.summary.textContent = matches.length
                ? `Showing ${start + 1}–${start + visible.size} of ${matches.length}`
                : "Showing 0 of 0";
            panel.pagination.replaceChildren();
            if (pageCount < 2) return;

            const addButton = (label, target, disabled = false) => {
                const button = document.createElement("button");
                button.type = "button";
                button.textContent = label;
                button.disabled = disabled;
                if (typeof label === "number") {
                    button.setAttribute("aria-label", `Page ${label}`);
                    if (label === panel.pageNumber) button.setAttribute("aria-current", "page");
                }
                button.addEventListener("click", () => {
                    panel.pageNumber = target;
                    renderPage(panel, label);
                });
                panel.pagination.append(button);
                if (label === restoreFocus && !disabled) button.focus();
            };

            addButton("Previous", panel.pageNumber - 1, panel.pageNumber === 1);
            let lastPage = 0;
            for (let number = 1; number <= pageCount; number++) {
                if (number !== 1 && number !== pageCount && Math.abs(number - panel.pageNumber) > 1) continue;
                if (number - lastPage > 1) {
                    const ellipsis = document.createElement("span");
                    ellipsis.textContent = "…";
                    ellipsis.setAttribute("aria-hidden", "true");
                    panel.pagination.append(ellipsis);
                }
                addButton(number, number);
                lastPage = number;
            }
            addButton("Next", panel.pageNumber + 1, panel.pageNumber === pageCount);
            if (restoreFocus !== null && !panel.pagination.contains(document.activeElement)) {
                panel.pagination.querySelector('[aria-current="page"]')?.focus();
            }
        };

        const resetPages = () => panels.forEach((panel) => {
            panel.pageNumber = 1;
            renderPage(panel);
        });

        toolbar.hidden = false;
        panels.forEach((panel) => { panel.footer.hidden = false; });
        search.addEventListener("input", resetPages);
        pageSize.addEventListener("change", () => {
            try {
                localStorage.setItem(storageKey, pageSize.value);
            } catch {
                // Apply the choice for this page even if it cannot be remembered.
            }
            resetPages();
        });
        board.addEventListener("ranking:sorted", ({target, detail: {key, direction}}) => {
            panels.forEach((panel) => {
                const header = panel.headers.find((column) => column.dataset.sortKey === key);
                if (header && panel.table !== target) panel.sortRows(header, direction);
            });
            resetPages();
        });
        resetPages();
    });

    document.querySelectorAll("[data-build-open]").forEach((button) => {
        const dialog = document.getElementById(button.dataset.buildOpen);
        if (dialog) {
            button.addEventListener("click", () => openDialog(dialog, button));
            prepareDialog(dialog, "[data-build-close]");
        } else {
            const accessDialog = document.querySelector("[data-access-prompt]");
            button.addEventListener("click", () => openDialog(accessDialog, button));
        }
    });

    document.querySelectorAll("[data-legacy-claim-open]").forEach((button) => {
        const dialog = document.getElementById(button.dataset.legacyClaimOpen);
        if (!dialog) return;
        button.addEventListener("click", () => openDialog(dialog, button));
        prepareDialog(dialog, "[data-legacy-claim-close]");
    });

    const accessDialog = document.querySelector("[data-access-prompt]");
    if (accessDialog) {
        const accessTitle = accessDialog.querySelector("#leaderboard-access-title");
        const accessMessage = accessDialog.querySelector("[data-access-message]");
        const signInLink = accessDialog.querySelector("[data-access-sign-in]");
        const prepareAccessDialog = (button) => {
            if (button.dataset.accessTitle) accessTitle.textContent = button.dataset.accessTitle;
            if (button.dataset.accessMessage) accessMessage.textContent = button.dataset.accessMessage;
            if (button.dataset.accessDestination && signInLink) {
                const url = new URL(signInLink.href);
                url.searchParams.set("next", button.dataset.accessDestination);
                signInLink.href = url.toString();
            }
        };
        prepareDialog(accessDialog, "[data-access-prompt-close]");
        document.querySelectorAll("[data-access-prompt-open]").forEach((button) => {
            button.addEventListener("click", () => {
                prepareAccessDialog(button);
                openDialog(accessDialog, button);
            });
        });

        document.querySelectorAll("[data-build-open]").forEach((button) => {
            if (document.getElementById(button.dataset.buildOpen)) return;
            button.addEventListener("click", () => prepareAccessDialog(button));
        });
    }
});
