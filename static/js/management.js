
(() => {
    "use strict";

    const isStudent = window.managementType === "students";
    const endpoint = isStudent ? "/students/" : "/courses/";
    const entity = isStudent ? "Student" : "Course";

    const $ = id => document.getElementById(id);

    const state = {
        page: 1,
        count: 0,
        records: [],
        courses: [],
        selected: new Set(),
        editingId: null,
        requestId: 0,
        confirmCallback: null,
        enrollmentId: null,
        enrollmentPage: 1
    };

    let recordModal;
    let confirmModal;
    let bulkModal;
    let enrollmentModal;
    let searchTimer;

    // Safe HTML escaping for API-provided text.

    function escape(value) {
        return String(value ?? "").replace(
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

    function idOf(record) {
        return Number(
            isStudent ? record.student_id : record.course_id
        );
    }

    function icons() {
        window.lucide?.createIcons();
    }

    function initials(name) {
        return String(name || "Student")
            .trim()
            .split(/\s+/)
            .slice(0, 2)
            .map(word => word[0] || "")
            .join("")
            .toUpperCase();
    }

    function errorMessage(error) {
        const errors = error.data?.errors;

        if (errors && typeof errors === "object") {
            return Object.entries(errors)
                .map(([key, value]) => {
                    const label = key.replaceAll("_", " ");

                    return `${label}: ${
                        Array.isArray(value)
                            ? value.join(", ")
                            : typeof value === "object"
                                ? JSON.stringify(value)
                                : value
                    }`;
                })
                .join("\n");
        }

        return error.message || "Unable to complete the request.";
    }

    function notify(message, type = "success") {
        const container = $("page-alert");

        container.replaceChildren();

        const alert = document.createElement("div");
        alert.className = `alert alert-${type}`;
        alert.textContent = message;
        alert.style.whiteSpace = "pre-line";

        container.appendChild(alert);

        setTimeout(() => alert.remove(), 6000);
    }

    function showError(id, error) {
        const element = $(id);
        element.textContent = errorMessage(error);
        element.hidden = false;
    }

    function hideError(id) {
        $(id).hidden = true;
    }

    function actionButton(action, id, icon, title, danger = false) {
        return `
            <button type="button"
                    class="action-button ${danger ? "danger" : ""}"
                    data-action="${action}"
                    data-id="${id}"
                    title="${title}"
                    aria-label="${title}">
                <i data-lucide="${icon}"></i>
            </button>
        `;
    }

    // Load all available courses for dropdowns.

    async function loadCourseOptions() {
        const courses = [];
        let page = 1;
        let hasNext = true;

        while (hasNext) {
            const data = await API.get(
                `/courses/?page=${page}&ordering=course_name`
            );

            if (Array.isArray(data)) {
                courses.push(...data);
                break;
            }

            courses.push(...(data.results || []));
            hasNext = Boolean(data.next);
            page++;
        }

        state.courses = courses;

        for (const id of [
            "student-course",
            "bulk-course",
            "course-filter"
        ]) {
            const select = $(id);

            if (!select) continue;

            const previous = select.value;

            select.replaceChildren(
                new Option(
                    id === "course-filter"
                        ? "All courses"
                        : "Select a course",
                    ""
                )
            );

            courses.forEach(course => {
                select.add(new Option(
                    `${course.course_code} — ${course.course_name}`,
                    course.course_id
                ));
            });

            select.value = previous;
        }
    }

    // Search, filter and ordering parameters.

    function queryParameters() {
        const params = new URLSearchParams();

        params.set("page", state.page);

        const search = $("search-input").value.trim();
        const ordering = $("ordering").value;

        if (search) params.set("search", search);
        if (ordering) params.set("ordering", ordering);

        if (isStudent) {
            const course = $("course-filter").value;
            const status = $("status-filter").value;

            if (course) params.set("course", course);
            if (status) params.set("is_active", status);

        } else {
            const min = $("min-duration").value;
            const max = $("max-duration").value;

            if (min) params.set("min_duration", min);
            if (max) params.set("max_duration", max);
        }

        return params;
    }

    // Render student table.

    function renderStudents() {
        const tbody = $("records");

        if (!state.records.length) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="6" class="empty-state">
                        No students found.
                    </td>
                </tr>
            `;
            return;
        }

        tbody.innerHTML = state.records.map(student => {
            const id = idOf(student);

            return `
                <tr>
                    <td>
                        <input type="checkbox"
                               class="form-check-input student-select"
                               data-id="${id}"
                               aria-label="Select student"
                               ${state.selected.has(id) ? "checked" : ""}>
                    </td>

                    <td>
                        <div class="student-identity">
                            <div class="student-avatar">
                                ${escape(initials(student.full_name))}
                            </div>

                            <div>
                                <div class="student-name">
                                    ${escape(student.full_name)}
                                </div>

                                <div class="student-email">
                                    ${escape(student.email)}
                                </div>

                                <div class="student-roll">
                                    ${escape(student.roll_number)}
                                </div>
                            </div>
                        </div>
                    </td>

                    <td>
                        <div class="fw-semibold">
                            ${escape(student.course?.course_name || "—")}
                        </div>
                        <small class="text-secondary">
                            ${escape(student.course?.course_code)}
                        </small>
                    </td>

                    <td>${escape(student.phone || "—")}</td>

                    <td>
                        <span class="status-badge ${
                            student.is_active
                                ? "status-active"
                                : "status-inactive"
                        }">
                            ${student.is_active ? "Active" : "Inactive"}
                        </span>
                    </td>

                    <td>
                        <div class="action-group">
                            ${actionButton(
                                "edit", id, "pencil", "Edit student"
                            )}

                            ${actionButton(
                                "toggle", id,
                                student.is_active
                                    ? "user-x" : "user-check",
                                student.is_active
                                    ? "Deactivate" : "Activate"
                            )}

                            ${actionButton(
                                "delete", id, "trash-2",
                                "Delete student", true
                            )}
                        </div>
                    </td>
                </tr>
            `;
        }).join("");
    }

    // Render course cards.

    function renderCourses() {
        const container = $("records");

        if (!state.records.length) {
            container.innerHTML = `
                <div class="col-12">
                    <div class="surface-card empty-state">
                        No courses found.
                    </div>
                </div>
            `;
            return;
        }

        container.innerHTML = state.records.map(course => {
            const id = idOf(course);

            return `
                <div class="col-md-6 col-xl-4">
                    <article class="course-card">

                        <div class="d-flex justify-content-between">
                            <div class="course-card-icon">
                                <i data-lucide="book-open"></i>
                            </div>

                            <div class="action-group">
                                ${actionButton(
                                    "edit", id, "pencil", "Edit course"
                                )}

                                ${actionButton(
                                    "delete", id, "trash-2",
                                    "Delete course", true
                                )}
                            </div>
                        </div>

                        <span class="course-code">
                            ${escape(course.course_code)}
                        </span>

                        <h3 class="course-card-name">
                            ${escape(course.course_name)}
                        </h3>

                        <div class="course-detail">
                            <i data-lucide="clock"></i>
                            ${escape(course.course_duration)} months
                        </div>

                        <div class="course-detail">
                            <i data-lucide="users"></i>
                            ${escape(course.enrolled_students ?? 0)}
                            enrolled students
                        </div>

                        <div class="course-card-footer">
                            <button class="course-view-button"
                                    data-action="enrollment"
                                    data-id="${id}">
                                View Enrolled Students
                            </button>

                            <i data-lucide="arrow-right"
                               class="text-secondary"></i>
                        </div>

                    </article>
                </div>
            `;
        }).join("");
    }

    // Update pagination controls.

    function updatePagination(data) {
        const count = state.count;
        const length = state.records.length;

        // Existing DRF pagination uses 10 records per page.
        const start = length ? (state.page - 1) * 10 + 1 : 0;
        const end = length ? start + length - 1 : 0;

        $("record-count").textContent =
            `${count} ${entity.toLowerCase()}${count === 1 ? "" : "s"} found`;

        $("page-info").textContent =
            `Showing ${start}–${end} of ${count}`;

        $("current-page").textContent = state.page;

        $("prev-page").disabled = !data.previous;
        $("next-page").disabled = !data.next;
    }

    async function loadRecords() {
        const requestId = ++state.requestId;

        $("record-count").textContent = "Loading...";

        try {
            const data = await API.get(
                `${endpoint}?${queryParameters()}`
            );

            // Ignore older responses after a new search.
            if (requestId !== state.requestId) return;

            state.records = Array.isArray(data)
                ? data
                : data.results || [];

            state.count = data.count ?? state.records.length;

            if (isStudent) {
                renderStudents();
                updateSelection();
            } else {
                renderCourses();
            }

            updatePagination(data);
            icons();

        } catch (error) {
            if (requestId !== state.requestId) return;

            if (error.status === 404 && state.page > 1) {
                state.page--;
                return loadRecords();
            }

            $("record-count").textContent = "Unable to load records";
            notify(errorMessage(error), "danger");
        }
    }

    function resetAndLoad() {
        state.page = 1;
        state.selected.clear();
        return loadRecords();
    }

    // Create and edit form.

    async function openForm(id = null) {
        const form = $("record-form");

        form.reset();
        hideError("form-error");

        state.editingId = id;

        $("modal-title").textContent =
            `${id === null ? "Add" : "Edit"} ${entity}`;

        $("save-record").textContent =
            id === null ? `Create ${entity}` : "Save Changes";

        if (isStudent) {
            form.elements.password.required = id === null;

            $("password-hint").textContent = id === null
                ? "Minimum 8 characters."
                : "Leave blank to keep the current password.";
        }

        try {
            if (isStudent) {
                await loadCourseOptions();
            }

            if (id !== null) {
                const record = await API.get(`${endpoint}${id}/`);

                if (isStudent) {
                    form.elements.full_name.value = record.full_name;
                    form.elements.roll_number.value = record.roll_number;
                    form.elements.email.value = record.email;
                    form.elements.phone.value = record.phone || "";

                    form.elements.course_id.value =
                        record.course?.course_id || "";

                } else {
                    form.elements.course_name.value = record.course_name;
                    form.elements.course_code.value = record.course_code;

                    form.elements.course_duration.value =
                        record.course_duration;
                }
            }

            recordModal.show();

        } catch (error) {
            notify(errorMessage(error), "danger");
        }
    }

    async function saveRecord(event) {
        event.preventDefault();

        const button = $("save-record");
        const originalText = button.textContent;

        hideError("form-error");

        button.disabled = true;
        button.textContent = "Saving...";

        const payload = Object.fromEntries(
            new FormData(event.currentTarget)
        );

        if (isStudent) {
            payload.course_id = Number(payload.course_id);

            if (!payload.password && state.editingId !== null) {
                delete payload.password;
            }
        } else {
            payload.course_duration = Number(
                payload.course_duration
            );
        }

        try {
            if (state.editingId === null) {
                await API.post(endpoint, payload);
                notify(`${entity} created successfully.`);
            } else {
                await API.patch(
                    `${endpoint}${state.editingId}/`,
                    payload
                );

                notify(`${entity} updated successfully.`);
            }

            recordModal.hide();

            await loadRecords();

        } catch (error) {
            showError("form-error", error);
        } finally {
            button.disabled = false;
            button.textContent = originalText;
        }
    }

    // Confirmation modal.

    function confirmAction(title, message, callback, options = false) {
        $("confirm-title").textContent = title;
        $("confirm-message").textContent = message;

        $("deletion-options").hidden = !options;
        $("deletion-mode").value = "deactivate";

        hideError("confirm-error");

        state.confirmCallback = callback;

        confirmModal.show();
    }

    async function executeConfirmation() {
        const button = $("confirm-action");

        button.disabled = true;
        hideError("confirm-error");

        try {
            if (state.confirmCallback) {
                await state.confirmCallback();
            }

            confirmModal.hide();
            await loadRecords();

        } catch (error) {
            showError("confirm-error", error);
        } finally {
            button.disabled = false;
        }
    }

    function deleteRecord(id) {
        const record = state.records.find(
            item => idOf(item) === id
        );

        const name = isStudent
            ? record?.full_name
            : record?.course_name;

        confirmAction(
            `Delete ${entity}`,
            isStudent
                ? `Choose how to remove or deactivate ${name}. Permanent deletion cannot be undone.`
                : `Delete ${name}? Courses with enrolled students cannot be deleted.`,
            async () => {
                const mode = $("deletion-mode").value;

                const suffix = isStudent
                    ? `?mode=${encodeURIComponent(mode)}`
                    : "";

                await API.delete(`${endpoint}${id}/${suffix}`);

                state.selected.delete(id);

                notify(
                    isStudent && mode === "deactivate"
                        ? "Student deactivated successfully."
                        : `${entity} deleted successfully.`
                );
            },
            isStudent
        );
    }

    // Activate or deactivate student.

    function toggleStudent(id) {
        const student = state.records.find(
            item => idOf(item) === id
        );

        if (!student) return;

        const action = student.is_active
            ? "deactivate"
            : "activate";

        confirmAction(
            `${action === "activate" ? "Activate" : "Deactivate"} Student`,
            `Are you sure you want to ${action} ${student.full_name}?`,
            async () => {
                await API.post(
                    `/students/${id}/${action}/`,
                    {}
                );

                notify(`Student ${action}d successfully.`);
            }
        );
    }

    // Bulk student selection.

    function updateSelection() {
        if (!isStudent) return;

        $("bulk-reassign").disabled = !state.selected.size;

        $("bulk-reassign").textContent = state.selected.size
            ? `Reassign Selected (${state.selected.size})`
            : "Reassign Selected";

        const all = $("select-all");
        const visible = state.records.map(idOf);

        all.checked = visible.length > 0 &&
            visible.every(id => state.selected.has(id));

        all.indeterminate = !all.checked &&
            visible.some(id => state.selected.has(id));
    }

    async function openBulkForm() {
        if (!state.selected.size) return;

        try {
            await loadCourseOptions();

            $("bulk-course").value = "";

            $("selected-count").textContent =
                `${state.selected.size} students selected.`;

            hideError("bulk-error");
            bulkModal.show();

        } catch (error) {
            notify(errorMessage(error), "danger");
        }
    }

    async function saveBulk(event) {
        event.preventDefault();

        const button = event.currentTarget.querySelector(
            'button[type="submit"]'
        );

        button.disabled = true;
        hideError("bulk-error");

        try {
            if (state.selected.size > 100) {
                throw new Error(
                    "Select a maximum of 100 students."
                );
            }

            const data = await API.post(
                "/students/bulk-reassign/",
                {
                    student_ids: [...state.selected],
                    course_id: Number($("bulk-course").value)
                }
            );

            state.selected.clear();
            bulkModal.hide();

            notify(
                `${data.updated_count ?? 0} students reassigned successfully.`
            );

            await loadRecords();

        } catch (error) {
            showError("bulk-error", error);
        } finally {
            button.disabled = false;
        }
    }

    // View enrolled students in a course.

    async function loadEnrollment() {
        hideError("enrollment-error");

        $("enrollment-prev").disabled = true;
        $("enrollment-next").disabled = true;

        $("enrollment-records").innerHTML = `
            <tr>
                <td colspan="4" class="empty-state">
                    Loading enrolled students...
                </td>
            </tr>
        `;

        try {
            const data = await API.get(
                `/courses/${state.enrollmentId}/students/` +
                `?page=${state.enrollmentPage}`
            );

            const rows = Array.isArray(data)
                ? data
                : data.results || [];

            $("enrollment-records").innerHTML = rows.length
                ? rows.map(student => `
                    <tr>
                        <td>${escape(student.roll_number)}</td>
                        <td>${escape(student.full_name)}</td>
                        <td>${escape(student.email)}</td>
                        <td>${escape(student.phone || "—")}</td>
                    </tr>
                `).join("")
                : `<tr><td colspan="4" class="empty-state">
                    No enrolled students.
                   </td></tr>`;

            $("enrollment-page").textContent =
                `Page ${state.enrollmentPage} · ` +
                `${data.count ?? rows.length} students`;

            $("enrollment-prev").disabled = !data.previous;
            $("enrollment-next").disabled = !data.next;

        } catch (error) {
            $("enrollment-records").replaceChildren();
            showError("enrollment-error", error);
        }
    }

    function openEnrollment(id) {
        const course = state.records.find(
            item => idOf(item) === id
        );

        state.enrollmentId = id;
        state.enrollmentPage = 1;

        $("enrollment-title").textContent =
            `${course?.course_name || "Course"} — Students`;

        enrollmentModal.show();
        loadEnrollment();
    }

    // Initialize all page events.

    async function initialize() {
        const user = await window.authReady;

        if (!user || user.role !== "ADMIN") return;

        recordModal = new bootstrap.Modal($("record-modal"));
        confirmModal = new bootstrap.Modal($("confirm-modal"));

        $("add-record").addEventListener(
            "click", () => openForm()
        );

        $("record-form").addEventListener(
            "submit", saveRecord
        );

        $("confirm-action").addEventListener(
            "click", executeConfirmation
        );

        $("reload-records").addEventListener(
            "click", loadRecords
        );

        $("search-input").addEventListener("input", () => {
            clearTimeout(searchTimer);

            searchTimer = setTimeout(resetAndLoad, 350);
        });

        $("ordering").addEventListener(
            "change", resetAndLoad
        );

        $("prev-page").addEventListener("click", () => {
            if (state.page > 1) {
                state.page--;
                loadRecords();
            }
        });

        $("next-page").addEventListener("click", () => {
            state.page++;
            loadRecords();
        });

        $("records").addEventListener("click", event => {
            const button = event.target.closest("[data-action]");

            if (!button) return;

            const id = Number(button.dataset.id);

            if (!Number.isSafeInteger(id) || id < 1) return;

            switch (button.dataset.action) {
                case "edit":
                    openForm(id);
                    break;
                case "delete":
                    deleteRecord(id);
                    break;
                case "toggle":
                    toggleStudent(id);
                    break;
                case "enrollment":
                    openEnrollment(id);
                    break;
            }
        });

        if (isStudent) {
            bulkModal = new bootstrap.Modal($("bulk-modal"));

            $("bulk-reassign").addEventListener(
                "click", openBulkForm
            );

            $("bulk-form").addEventListener(
                "submit", saveBulk
            );

            $("course-filter").addEventListener(
                "change", resetAndLoad
            );

            $("status-filter").addEventListener(
                "change", resetAndLoad
            );

            $("records").addEventListener("change", event => {
                if (!event.target.matches(".student-select")) {
                    return;
                }

                const id = Number(event.target.dataset.id);

                if (event.target.checked) {
                    state.selected.add(id);
                } else {
                    state.selected.delete(id);
                }

                updateSelection();
            });

            $("select-all").addEventListener("change", event => {
                state.records.forEach(record => {
                    const id = idOf(record);

                    if (event.target.checked) {
                        state.selected.add(id);
                    } else {
                        state.selected.delete(id);
                    }
                });

                renderStudents();
                updateSelection();
                icons();
            });

            try {
                await loadCourseOptions();
            } catch (error) {
                notify(errorMessage(error), "danger");
            }

        } else {
            enrollmentModal = new bootstrap.Modal(
                $("enrollment-modal")
            );

            for (const id of ["min-duration", "max-duration"]) {
                $(id).addEventListener("change", resetAndLoad);
            }

            $("enrollment-prev").addEventListener("click", () => {
                if (state.enrollmentPage > 1) {
                    state.enrollmentPage--;
                    loadEnrollment();
                }
            });

            $("enrollment-next").addEventListener("click", () => {
                state.enrollmentPage++;
                loadEnrollment();
            });
        }

        await loadRecords();
    }

    document.addEventListener("DOMContentLoaded", initialize);
})();
