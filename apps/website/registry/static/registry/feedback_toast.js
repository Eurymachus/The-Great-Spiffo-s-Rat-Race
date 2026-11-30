// Immediate action feedback, separate from persistent live site notifications.
window.RatRaceToast = (() => {
    const active = new Set();
    document.addEventListener("page:before-change", () => [...active].forEach(dismiss => dismiss()));
    return {
        show({message, type = "info", title, signal, duration = ["error", "warning"].includes(type) ? 0 : 7000}) {
            if (!["info", "success", "warning", "error"].includes(type)) throw new Error("Invalid feedback toast type");
            if (signal?.aborted) return () => {};
            const host = document.activeElement?.closest("dialog[open]") || document.body;
            let region = host.querySelector(":scope > .feedback-toast-region");
            if (!region) {
                region = document.createElement("div");
                region.className = "feedback-toast-region";
                region.setAttribute("aria-label", "Action messages");
                host.append(region);
            }
            const toast = document.createElement("div");
            toast.className = `feedback-toast feedback-toast--${type}`;
            const announcement = document.createElement("div");
            announcement.className = "feedback-toast-copy";
            announcement.setAttribute("role", ["error", "warning"].includes(type) ? "alert" : "status");
            announcement.setAttribute("aria-atomic", "true");
            const icon = document.createElement("span");
            icon.className = "feedback-toast-icon";
            icon.setAttribute("aria-hidden", "true");
            icon.textContent = type === "success" ? "\u2713" : type === "info" ? "i" : "!";
            const close = document.createElement("button");
            close.type = "button";
            close.className = "feedback-toast-close";
            close.setAttribute("aria-label", "Dismiss message");
            close.textContent = "\u00d7";
            toast.append(icon, announcement, close);
            region.append(toast);
            // Render above a modal when feedback originates in one.
            let timer;
            let announceTimer;
            const dismiss = () => {
                clearTimeout(timer);
                clearTimeout(announceTimer);
                toast.remove();
                if (!region.children.length) region.remove();
                signal?.removeEventListener("abort", dismiss);
                host.removeEventListener("close", dismiss);
                active.delete(dismiss);
            };
            const schedule = () => {
                clearTimeout(timer);
                if (duration > 0 && !toast.matches(":hover") && !toast.contains(document.activeElement)) timer = setTimeout(dismiss, duration);
            };
            // Populate the mounted live region so repeated messages are announced.
            announceTimer = setTimeout(() => {
                const heading = document.createElement("strong");
                heading.textContent = title || ({error: "Something needs attention", warning: "Please check", success: "Done", info: "Information"}[type]);
                const detail = document.createElement("span");
                detail.textContent = message;
                announcement.append(heading, detail);
            }, 0);
            close.addEventListener("click", dismiss);
            toast.addEventListener("pointerenter", () => clearTimeout(timer));
            toast.addEventListener("pointerleave", schedule);
            toast.addEventListener("focusin", () => clearTimeout(timer));
            toast.addEventListener("focusout", () => setTimeout(schedule, 0));
            host.addEventListener("close", dismiss);
            signal?.addEventListener("abort", dismiss, {once: true});
            active.add(dismiss);
            schedule();
            return dismiss;
        },
    };
})();

// Server messages travel inside main so soft navigation can announce them too.
(() => {
    const announce = () => {
        document.querySelectorAll("[data-action-message]").forEach(message => {
            const tags = (message.dataset.messageType || "").split(/\s+/);
            const type = ["error", "warning", "success", "info"].find(tag => tags.includes(tag)) || "info";
            window.RatRaceToast.show({message: message.textContent.trim(), type});
            message.remove();
        });
        document.querySelectorAll("[data-action-messages]").forEach(list => list.remove());
    };
    document.addEventListener("page:loaded", announce);
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", announce, {once: true});
    else announce();
})();
