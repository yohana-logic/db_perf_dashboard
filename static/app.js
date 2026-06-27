(function () {
    "use strict";

    // ---- Helpers ----
    const $ = (id) => document.getElementById(id);
    const show = (el) => el.classList.remove("hidden");
    const hide = (el) => el.classList.add("hidden");
    const setText = (el, text) => { el.textContent = text; };
    const error = (id, msg) => {
        const el = $(id);
        el.textContent = msg;
        show(el);
    };
    const clearError = (id) => hide($(id));

    function formatNum(n) {
        return Number(n).toLocaleString();
    }

    // ---- Stats ----
    async function loadStats() {
        try {
            const res = await fetch("/api/stats");
            const data = await res.json();
            setText($("ni-count"), formatNum(data.ni_count));
            setText($("i-count"), formatNum(data.i_count));
            setText($("idx-size"), data.idx_size);
        } catch (e) {
            console.error("Stats load failed", e);
        }
    }

    // ---- Table renderer ----
    function renderTable(rows) {
        if (!rows || rows.length === 0) return "<p class='no-result'>No records found</p>";
        const cols = Object.keys(rows[0]);
        let html = "<table><thead><tr>";
        cols.forEach((c) => { html += `<th>${c}</th>`; });
        html += "</tr></thead><tbody>";
        rows.forEach((r) => {
            html += "<tr>";
            cols.forEach((c) => { html += `<td>${r[c]}</td>`; });
            html += "</tr>";
        });
        html += "</tbody></table>";
        return html;
    }

    // ---- Speedup helper ----
    function renderSpeedup(niTime, iTime, containerId) {
        const el = $(containerId);
        if (iTime === 0) {
            el.textContent = "Indexed search was instantaneous!";
            el.className = "speedup-banner";
            return;
        }
        const ratio = niTime / iTime;
        const faster = ratio >= 1;
        const x = faster ? ratio : (1 / ratio);
        el.textContent = `${
            faster ? "Indexed" : "Non-indexed"
        } was ${x.toFixed(1)}x ${faster ? "faster" : "slower"}. ` +
            `Non-indexed: ${niTime.toFixed(2)} ms | Indexed: ${iTime.toFixed(2)} ms`;
        el.className = "speedup-banner" + (faster ? "" : " slower");
    }

    // ---- Generic API call ----
    async function apiCall(url, body, loadingId, errorId, resultId, cb) {
        clearError(errorId);
        hide($(resultId));
        show($(loadingId));

        try {
            const res = await fetch(url, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(body),
            });
            const data = await res.json();
            hide($(loadingId));
            if (data.error) {
                error(errorId, data.error);
                return;
            }
            show($(resultId));
            cb(data);
        } catch (e) {
            hide($(loadingId));
            error(errorId, "Network error: " + e.message);
        }
    }

    // ---- Search ----
    $("search-btn").addEventListener("click", () => {
        const email = $("search-input").value.trim();
        if (!email) { error("search-error", "Please enter an email"); return; }

        apiCall("/api/search", { email }, "search-loading", "search-error", "search-results", (data) => {
            setText($("ni-search-time"), data.ni_time.toFixed(2));
            setText($("i-search-time"), data.i_time.toFixed(2));
            $("ni-search-table").innerHTML = renderTable(data.ni_rows);
            $("i-search-table").innerHTML = renderTable(data.i_rows);
            $("ni-search-plan").textContent = data.ni_plan.join("\n");
            $("i-search-plan").textContent = data.i_plan.join("\n");
            renderSpeedup(data.ni_time, data.i_time, "search-speedup");
        });
    });

    $("search-input").addEventListener("keydown", (e) => {
        if (e.key === "Enter") $("search-btn").click();
    });

    // ---- Update ----
    $("update-btn").addEventListener("click", () => {
        const oldEmail = $("update-old").value.trim();
        const newEmail = $("update-new").value.trim();
        if (!oldEmail || !newEmail) { error("update-error", "Both fields required"); return; }

        apiCall("/api/update", { old_email: oldEmail, new_email: newEmail },
            "update-loading", "update-error", "update-results", (data) => {
                setText($("ni-upd-time"), data.ni_time.toFixed(2));
                setText($("i-upd-time"), data.i_time.toFixed(2));
                setText($("ni-upd-affected"), `Rows affected: ${data.ni_affected}`);
                setText($("i-upd-affected"), `Rows affected: ${data.i_affected}`);
                renderSpeedup(data.ni_time, data.i_time, "update-speedup");
                loadStats();
            });
    });

    // ---- Delete ----
    $("delete-btn").addEventListener("click", () => {
        const email = $("delete-input").value.trim();
        if (!email) { error("delete-error", "Please enter an email"); return; }

        apiCall("/api/delete", { email },
            "delete-loading", "delete-error", "delete-results", (data) => {
                setText($("ni-del-time"), data.ni_time.toFixed(2));
                setText($("i-del-time"), data.i_time.toFixed(2));
                setText($("ni-del-affected"), `Rows affected: ${data.ni_affected}`);
                setText($("i-del-affected"), `Rows affected: ${data.i_affected}`);
                renderSpeedup(data.ni_time, data.i_time, "delete-speedup");
                loadStats();
            });
    });

    // ---- Init ----
    loadStats();
})();
