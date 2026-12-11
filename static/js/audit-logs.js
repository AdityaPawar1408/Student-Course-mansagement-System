
(() => {
    "use strict";

    const $ = id => document.getElementById(id);

    const state = {
        page: 1,
        requestId: 0,
        detailRequestId: 0,
        filters: new URLSearchParams()
    };

    let auditModal;

    function escape(value) {
        return String(value ?? "—").replace(
            /[&<>"']/g,
            character => ({
                "&": "&amp;",
                "<": "&lt;",
                ">": "&gt;",
                '"': "&quot;",
                "'": "&#39;"
            })[character]
        );
    }

    function setText(id, value) {
        $(id).textContent = value ?? "—";
    }

    function formatDate(value) {
        if (!value) return "—";

        const date = new Date(value);

        if (Number.isNaN(date.getTime())) return "—";

        return date.toLocaleString("en-IN", {
            day: "2-digit",
            month: "short",
            year: "numeric",
            hour: "2-digit",
            minute: "2-digit"
        });
    }

    function notify(message, type = "danger") {
        const container = $("page-alert");

        container.replaceChildren();

        const alert = document.createElement("div");

        alert.className = `alert alert-${type}`;
        alert.textContent = message;

        container.appendChild(alert);
    }

    function collectFilters() {
        const params = new URLSearchParams();

        const fields = {
            "action-filter": "action",
            "resource-filter": "resource_type",
            "resource-id": "resource_id",
            "actor-id": "actor_id_snapshot",
            "ordering": "ordering"
        };

        Object.entries(fields).forEach(([id, parameter]) => {
            const value = $(id).value.trim();

            if (value) params.set(parameter, value);
        });

        for (const id of ["resource-id", "actor-id"]) {
            const input = $(id);

            if (input.value && (
                !input.checkValidity() ||
                !Number.isSafeInteger(Number(input.value))
            )) {
                throw new Error(
                    "Resource and actor IDs must be positive integers."
                );
            }
        }

        const start = $("start-date").value;
        const end = $("end-date").value;

        if (start && end && start > end) {
            throw new Error(
                "Start date cannot be after end date."
            );
        }

        // Convert browser-local dates to UTC timestamps.

        if (start) {
            params.set(
                "start_date",
                new Date(`${start}T00:00:00`).toISOString()
            );
        }

        if (end) {
            params.set(
                "end_date",
                new Date(`${end}T23:59:59.999`).toISOString()
            );
        }

        return params;
    }

    function actionBadge(action) {
        const value = String(action || "UNKNOWN");

        const allowed = [
            "create",
            "update",
            "delete",
            "activate",
            "deactivate",
            "reassign",
            "bulk_reassign"
        ];

        const style = allowed.includes(value.toLowerCase())
            ? value.toLowerCase()
            : "";

        return `
            <span class="activity-action ${style}">
                ${escape(value.replaceAll("_", " "))}
            </span>
        `;
    }

    function renderLogs(rows) {
        const tbody = $("audit-records");

        if (!rows.length) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="7" class="empty-state">
                        No audit logs match your filters.
                    </td>
                </tr>
            `;

            return;
        }

        tbody.innerHTML = rows.map(log => `
            <tr>
                <td class="fw-semibold">
                    #${escape(log.audit_id)}
                </td>

                <td>${actionBadge(log.action)}</td>

                <td>
                    <span class="resource-badge">
                        ${escape(log.resource_type)}
                    </span>
                </td>

                <td>${escape(log.resource_id)}</td>

                <td>${escape(log.actor_id_snapshot)}</td>

                <td>${escape(formatDate(log.created_at))}</td>

                <td>
                    <button type="button"
                            class="action-button"
                            data-log-id="${escape(log.audit_id)}"
                            title="View details"
                            aria-label="View audit details">
                        <i data-lucide="eye"></i>
                    </button>
                </td>
            </tr>
        `).join("");

        window.lucide?.createIcons();
    }

    function updatePagination(data, rows) {
        const count = data.count ?? rows.length;

        const start = rows.length
            ? (state.page - 1) * 10 + 1
            : 0;

        const end = rows.length
            ? start + rows.length - 1
            : 0;

        setText("record-count", `${count} records found`);
        setText("page-info", `Showing ${start}–${end} of ${count}`);
        setText("current-page", state.page);

        $("prev-page").disabled = !data.previous;
        $("next-page").disabled = !data.next;
    }

    async function loadLogs() {
        const requestId = ++state.requestId;

        $("refresh-logs").disabled = true;
        $("prev-page").disabled = true;
        $("next-page").disabled = true;

        setText("record-count", "Loading...");

        try {
            const params = new URLSearchParams(state.filters);

            params.set("page", state.page);

            const data = await API.get(
                `/audit-logs/?${params}`
            );

            if (requestId !== state.requestId) return;

            const rows = Array.isArray(data)
                ? data
                : data.results || [];

            renderLogs(rows);
            updatePagination(data, rows);

        } catch (error) {
            if (requestId !== state.requestId) return;

            $("audit-records").innerHTML = `
                <tr>
                    <td colspan="7" class="empty-state">
                        Unable to load audit logs.
                    </td>
                </tr>
            `;

            setText("record-count", "Request failed");
            setText("page-info", "Please retry");

            notify(error.message || "Unable to load audit logs.");

        } finally {
            if (requestId === state.requestId) {
                $("refresh-logs").disabled = false;
            }
        }
    }

    function applyFilters() {
        try {
            state.filters = collectFilters();
            state.page = 1;

            $("page-alert").replaceChildren();

            loadLogs();

        } catch (error) {
            notify(error.message);
        }
    }

    function resetFilters() {
        for (const id of [
            "action-filter",
            "resource-filter",
            "resource-id",
            "actor-id",
            "start-date",
            "end-date"
        ]) {
            $(id).value = "";
        }

        $("ordering").value = "-created_at";

        applyFilters();
    }

    async function openDetails(id) {
        const requestId = ++state.detailRequestId;

        $("audit-detail-error").hidden = true;

        for (const field of [
            "detail-id",
            "detail-action",
            "detail-resource",
            "detail-resource-id",
            "detail-actor",
            "detail-date"
        ]) {
            setText(field, "—");
        }

        setText("detail-metadata", "Loading...");

        auditModal.show();

        try {
            const log = await API.get(`/audit-logs/${id}/`);

            if (requestId !== state.detailRequestId) return;

            setText("detail-id", log.audit_id);
            setText("detail-action", log.action);
            setText("detail-resource", log.resource_type);
            setText("detail-resource-id", log.resource_id);
            setText("detail-actor", log.actor_id_snapshot);
            setText("detail-date", formatDate(log.created_at));

            // textContent prevents metadata from becoming HTML.

            setText(
                "detail-metadata",
                JSON.stringify(log.metadata ?? {}, null, 2)
            );

        } catch (error) {
            if (requestId !== state.detailRequestId) return;

            const element = $("audit-detail-error");

            element.textContent =
                error.message || "Unable to load audit details.";

            element.hidden = false;

            setText("detail-metadata", "{}");
        }
    }

    async function initialize() {
        const user = await window.authReady;

        if (!user || user.role !== "ADMIN") return;

        auditModal = new bootstrap.Modal($("audit-modal"));

        $("refresh-logs").addEventListener(
            "click", loadLogs
        );

        $("apply-filters").addEventListener(
            "click", applyFilters
        );

        $("reset-filters").addEventListener(
            "click", resetFilters
        );

        $("prev-page").addEventListener("click", () => {
            if (state.page > 1) {
                state.page--;
                loadLogs();
            }
        });

        $("next-page").addEventListener("click", () => {
            state.page++;
            loadLogs();
        });

        $("audit-records").addEventListener("click", event => {
            const button = event.target.closest("[data-log-id]");

            if (!button) return;

            const id = Number(button.dataset.logId);

            if (Number.isSafeInteger(id) && id > 0) {
                openDetails(id);
            }
        });

        applyFilters();
    }

    document.addEventListener(
        "DOMContentLoaded",
        initialize
    );
})();
