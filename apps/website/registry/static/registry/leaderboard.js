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

    document.querySelectorAll("[data-ranking-progress-info]").forEach((anchor) => {
        const element = document.getElementById(anchor.getAttribute("aria-describedby"));
        if (!element || !window.RatRaceHint) return;
        const hint = window.RatRaceHint.create({anchor, element, placement: "bottom", signal: pageSignal});
        let pinned = false;
        let hideTimer;
        const show = () => {
            window.clearTimeout(hideTimer);
            hint.show();
        };
        const hide = () => {
            window.clearTimeout(hideTimer);
            pinned = false;
            hint.hide();
        };
        const hideIfAway = () => {
            window.clearTimeout(hideTimer);
            hideTimer = window.setTimeout(() => {
                if (!pinned && document.activeElement !== anchor &&
                    !anchor.matches(":hover") && !element.matches(":hover")) hide();
            }, 160);
        };
        anchor.addEventListener("pointerenter", show);
        anchor.addEventListener("pointerleave", hideIfAway);
        anchor.addEventListener("focus", show);
        anchor.addEventListener("blur", hideIfAway);
        anchor.addEventListener("click", () => {
            if (pinned) hide();
            else {
                pinned = true;
                show();
            }
        });
        element.addEventListener("pointerenter", show);
        element.addEventListener("pointerleave", hideIfAway);
        document.addEventListener("pointerdown", (event) => {
            if (!anchor.contains(event.target) && !element.contains(event.target)) hide();
        }, {signal: pageSignal});
        document.addEventListener("focusin", (event) => {
            if (event.target !== anchor) hide();
        }, {signal: pageSignal});
        document.addEventListener("keydown", (event) => {
            if (event.key === "Escape" && !element.hidden) hide();
        }, {signal: pageSignal});
        pageSignal.addEventListener("abort", () => window.clearTimeout(hideTimer), {once: true});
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

        tables.set(table, {headers, rows, sortRows, sortState: () => [activeKey, activeDirection]});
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
        const locationState = new URL(location.href);
        let pageSize = "20";
        const storageKey = "rat-race-ranking-page-size";
        try {
            const saved = localStorage.getItem(storageKey);
            const sizes = [...board.querySelectorAll("[data-ranking-page-size]")];
            if (sizes.some((button) => button.dataset.rankingPageSize === saved)) pageSize = saved;
        } catch {
            // The table remains usable when storage is blocked.
        }
        const allowedSizes = ["10", "20", "50", "100", "all"];
        const returnSize = locationState.searchParams.get("size");
        if (allowedSizes.includes(returnSize)) pageSize = returnSize;

        const panels = [...board.querySelectorAll('[role="tabpanel"]')].map((panel) => {
            const table = panel.querySelector("[data-sortable-ranking]");
            return {
                element: panel, table, ...tables.get(table), pageNumber: 1,
                toolbar: panel.querySelector("[data-ranking-toolbar]"),
                sizes: [...panel.querySelectorAll("[data-ranking-page-size]")],
                footer: panel.querySelector("[data-ranking-footer]"),
                summary: panel.querySelector("[data-ranking-summary]"),
                pagination: panel.querySelector("[data-ranking-pagination]"),
                page: panel.querySelector("[data-ranking-page]"),
                previous: panel.querySelector("[data-ranking-previous]"),
                next: panel.querySelector("[data-ranking-next]"),
            };
        });

        const renderPage = (panel) => {
            const {rows, previous, next} = panel;
            const size = Number(pageSize) || Math.max(rows.length, 1);
            const pageCount = Math.max(1, Math.ceil(rows.length / size));
            panel.pageNumber = Math.max(1, Math.min(panel.pageNumber, pageCount));
            const start = (panel.pageNumber - 1) * size;
            const end = Math.min(start + size, rows.length);
            rows.forEach((row, index) => { row.hidden = index < start || index >= end; });
            panel.summary.textContent = rows.length
                ? `Showing ${start + 1} to ${end} of ${rows.length}`
                : "Showing 0 of 0";
            panel.pagination.hidden = pageCount < 2;
            panel.page.textContent = `Page ${panel.pageNumber} of ${pageCount}`;
            panel.sizes.forEach((button) => {
                button.setAttribute("aria-pressed", String(button.dataset.rankingPageSize === pageSize));
            });
            const focused = document.activeElement;
            previous.disabled = panel.pageNumber === 1;
            next.disabled = panel.pageNumber === pageCount;
            if (focused === previous && previous.disabled && !next.disabled) next.focus();
            if (focused === next && next.disabled && !previous.disabled) previous.focus();
        };

        const resetPages = () => panels.forEach((panel) => {
            panel.pageNumber = 1;
            renderPage(panel);
        });

        panels.forEach((panel) => {
            panel.toolbar.hidden = false;
            panel.sizes.forEach((button) => {
                button.addEventListener("click", () => {
                    pageSize = button.dataset.rankingPageSize;
                    try {
                        localStorage.setItem(storageKey, pageSize);
                    } catch {
                        // Apply the choice for this page even if it cannot be remembered.
                    }
                    resetPages();
                });
            });
            panel.footer.hidden = false;
            panel.previous.addEventListener("click", () => {
                panel.pageNumber--;
                renderPage(panel);
            });
            panel.next.addEventListener("click", () => {
                panel.pageNumber++;
                renderPage(panel);
            });
        });
        board.addEventListener("ranking:sorted", ({target, detail: {key, direction}}) => {
            panels.forEach((panel) => {
                const header = panel.headers.find((column) => column.dataset.sortKey === key);
                if (header && panel.table !== target) panel.sortRows(header, direction);
            });
            resetPages();
        });
        const restoredPanel = panels.find(({element}) =>
            element.getAttribute("aria-labelledby") === `ranking-tab-${locationState.hash.slice(1)}`
        ) || panels[0];
        const savedSort = locationState.searchParams.get("sort");
        const savedDirection = locationState.searchParams.get("direction");
        if (savedDirection === "ascending" || savedDirection === "descending") {
            panels.forEach((panel) => {
                const header = panel.headers.find((column) => column.dataset.sortKey === savedSort);
                if (header) panel.sortRows(header, savedDirection);
            });
        }
        const numberFromUrl = (key) => {
            const value = locationState.searchParams.get(key);
            return /^\d{1,6}$/.test(value || "") ? Number(value) : null;
        };
        restoredPanel.pageNumber = numberFromUrl("page") || 1;
        panels.forEach(renderPage);
        const left = numberFromUrl("x");
        const top = numberFromUrl("y");
        // Restore after the tab initializer has made the destination panel visible.
        if (left !== null || top !== null) queueMicrotask(() => {
            if (pageSignal.aborted) return;
            if (left !== null) restoredPanel.table.parentElement.scrollLeft = left;
            if (top !== null) window.scrollTo({top, behavior: "instant"});
        });

        const attachBoardOrigin = (event) => {
            const link = event.target.closest("[data-ranking-destination]");
            if (!link) return;
            const panel = panels.find(({element}) => element.contains(link));
            if (!panel) return;
            const tab = document.getElementById(panel.element.getAttribute("aria-labelledby"));
            const boardUrl = new URL(location.href);
            const [sort, direction] = panel.sortState();
            const state = {
                sort, direction, size: pageSize, page: panel.pageNumber,
                y: Math.round(window.scrollY), x: Math.round(panel.table.parentElement.scrollLeft),
            };
            Object.entries(state).forEach(([key, value]) => boardUrl.searchParams.set(key, value));
            boardUrl.hash = tab.dataset.tabSlug;
            history.replaceState(history.state, "", boardUrl);

            const destination = new URL(link.href);
            destination.searchParams.set("board", boardUrl.pathname + "?" + new URLSearchParams(state) + boardUrl.hash);
            link.href = destination.href;
        };
        board.addEventListener("click", attachBoardOrigin, {capture: true});
        board.addEventListener("auxclick", attachBoardOrigin, {capture: true});
        board.addEventListener("contextmenu", attachBoardOrigin, {capture: true});
    });

    document.querySelectorAll("[data-build-open]").forEach((button) => {
        const dialog = document.getElementById(button.dataset.buildOpen);
        if (dialog) {
            button.addEventListener("click", () => openDialog(dialog, button));
            prepareDialog(dialog, "[data-build-close]");
        }
    });

    document.querySelectorAll("[data-legacy-claim-open]").forEach((button) => {
        const dialog = document.getElementById(button.dataset.legacyClaimOpen);
        if (!dialog) return;
        button.addEventListener("click", () => openDialog(dialog, button));
        prepareDialog(dialog, "[data-legacy-claim-close]");
    });

    document.querySelectorAll("[data-access-prompt]").forEach((accessDialog) => {
        const accessTitle = document.getElementById(accessDialog.getAttribute("aria-labelledby"));
        const accessMessage = accessDialog.querySelector("[data-access-message]");
        const signInLink = accessDialog.querySelector("[data-access-sign-in]");
        const prepareAccessDialog = (button) => {
            if (button.dataset.accessTitle && accessTitle) accessTitle.textContent = button.dataset.accessTitle;
            if (button.dataset.accessMessage && accessMessage) accessMessage.textContent = button.dataset.accessMessage;
            if (button.dataset.accessDestination && signInLink) {
                const url = new URL(signInLink.href);
                url.searchParams.set("next", button.dataset.accessDestination);
                signInLink.href = url.toString();
            }
        };
        prepareDialog(accessDialog, "[data-access-prompt-close]");
        const board = accessDialog.closest("[data-leaderboard-page]") || document;
        board.querySelectorAll("[data-access-prompt-open], [data-build-open]").forEach((button) => {
            if (button.dataset.buildOpen && document.getElementById(button.dataset.buildOpen)) return;
            button.addEventListener("click", () => {
                prepareAccessDialog(button);
                openDialog(accessDialog, button);
            });
        });
    });
});
