
(() => {
    "use strict";

    const charts = {};
    let loading = false;

    const colors = {
        primary: "#4f46e5",
        primaryLight: "#818cf8",
        green: "#10b981",
        orange: "#f59e0b",
        red: "#f87171",
        muted: "#64748b",
        grid: "#e2e8f0"
    };

    if (window.Chart) {
        Chart.defaults.font.family = "Inter, Arial, sans-serif";
        Chart.defaults.font.size = 11;
        Chart.defaults.color = colors.muted;
    }

    function setText(id, value) {
        const element = document.getElementById(id);

        if (element) {
            element.textContent = value;
        }
    }

    function number(value) {
        const result = Number(value);

        return Number.isFinite(result) ? result : 0;
    }

    function formatNumber(value) {
        return value === null || value === undefined
            ? "—"
            : number(value).toLocaleString();
    }

    function listFrom(data, keys = []) {
        if (Array.isArray(data)) return data;

        for (const key of ["results", ...keys, "data"]) {
            if (Array.isArray(data?.[key])) {
                return data[key];
            }
        }

        throw new Error("Unexpected API response structure.");
    }

    function showAlert(message) {
        const container = document.getElementById("page-alert");

        container.replaceChildren();

        const alert = document.createElement("div");
        alert.className = "alert alert-warning";
        alert.textContent = message;

        container.appendChild(alert);
    }

    function emptyState(container, message) {
        const element = document.createElement("div");

        element.className = "empty-state";
        element.textContent = message;

        container.replaceChildren(element);
    }

    function createChart(id, config) {
        if (!window.Chart) {
            throw new Error("Chart.js could not be loaded.");
        }

        if (charts[id]) {
            charts[id].destroy();
        }

        charts[id] = new Chart(
            document.getElementById(id),
            config
        );
    }

    // STATISTICS

    async function loadStatistics() {
        const data = await API.get("/dashboard/stats/");

        setText(
            "total-students",
            formatNumber(data.total_students)
        );

        setText(
            "active-students",
            formatNumber(data.active_students)
        );

        setText(
            "inactive-students",
            formatNumber(data.inactive_students)
        );

        setText(
            "total-courses",
            formatNumber(data.total_courses)
        );

        setText(
            "new-students",
            formatNumber(data.new_students_this_month)
        );

        setText(
            "active-rate",
            data.active_student_percentage == null
                ? "—"
                : `${number(data.active_student_percentage).toFixed(1)}%`
        );

        setText(
            "average-students",
            data.average_students_per_course == null
                ? "—"
                : number(data.average_students_per_course).toFixed(1)
        );

        renderStatusChart(data);
    }

    // STUDENT STATUS DOUGHNUT

    function renderStatusChart(data) {
        createChart("status-chart", {
            type: "doughnut",

            data: {
                labels: ["Active", "Inactive"],

                datasets: [{
                    data: [
                        number(data.active_students),
                        number(data.inactive_students)
                    ],

                    backgroundColor: [
                        colors.green,
                        colors.red
                    ],

                    borderWidth: 0,
                    hoverOffset: 5
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: "73%",

                plugins: {
                    legend: {
                        position: "bottom",
                        labels: {
                            usePointStyle: true,
                            padding: 20
                        }
                    }
                }
            }
        });
    }

    // REGISTRATION TRENDS

    async function loadRegistrationTrends() {
        const months = document.getElementById("trend-months").value;

        const data = await API.get(
            `/dashboard/registration-trends/?months=${months}`
        );

        const rows = listFrom(data, [
            "trends",
            "registration_trends",
            "registrations",
            "monthly_registrations"
        ]);

        const labels = rows.map(item =>
            item.month_label ??
            item.label ??
            item.month ??
            item.period
        );

        const values = rows.map(item => {
            const value =
                item.total_students ??
                item.registrations ??
                item.student_count ??
                item.count ??
                item.new_students ??
                item.registration_count;

            if (value == null) {
                throw new Error(
                    "Registration count field not recognized."
                );
            }

            return number(value);
        });

        createChart("registration-chart", {
            type: "line",

            data: {
                labels,

                datasets: [{
                    label: "Registrations",
                    data: values,
                    borderColor: colors.primary,
                    backgroundColor: "rgba(79,70,229,.09)",
                    borderWidth: 2.5,
                    fill: true,
                    tension: 0.35,
                    pointRadius: 4,
                    pointHoverRadius: 6,
                    pointBackgroundColor: "#ffffff",
                    pointBorderColor: colors.primary,
                    pointBorderWidth: 2
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                interaction: {
                    intersect: false,
                    mode: "index"
                },

                plugins: {
                    legend: {
                        display: false
                    }
                },

                scales: {
                    x: {
                        grid: {
                            display: false
                        }
                    },

                    y: {
                        beginAtZero: true,
                        ticks: {
                            precision: 0
                        },
                        grid: {
                            color: colors.grid
                        }
                    }
                }
            }
        });
    }

    // COURSE ENROLLMENT

    async function loadEnrollment() {
        const data = await API.get(
            "/dashboard/course-enrollment/"
        );

        const rows = listFrom(data, [
            "courses",
            "enrollment",
            "course_enrollment"
        ]);

        // Keep the chart readable for large course lists.
        const visibleRows = rows.slice(0, 10);

        createChart("enrollment-chart", {
            type: "bar",

            data: {
                labels: visibleRows.map(
                    item => item.course_code ?? item.course_name
                ),

                datasets: [
                    {
                        label: "Active",
                        data: visibleRows.map(
                            item => number(item.active_students)
                        ),
                        backgroundColor: colors.primary,
                        borderRadius: 5
                    },
                    {
                        label: "Inactive",
                        data: visibleRows.map(
                            item => number(item.inactive_students)
                        ),
                        backgroundColor: "#c7d2fe",
                        borderRadius: 5
                    }
                ]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                plugins: {
                    legend: {
                        position: "bottom",
                        labels: {
                            usePointStyle: true
                        }
                    }
                },

                scales: {
                    x: {
                        stacked: true,
                        grid: {
                            display: false
                        }
                    },

                    y: {
                        stacked: true,
                        beginAtZero: true,
                        ticks: {
                            precision: 0
                        },
                        grid: {
                            color: colors.grid
                        }
                    }
                }
            }
        });
    }

    // POPULAR COURSES

    async function loadPopularCourses() {
        const data = await API.get(
            "/dashboard/popular-courses/?limit=5"
        );

        const rows = listFrom(data, [
            "courses",
            "popular_courses"
        ]);

        const container = document.getElementById(
            "popular-courses"
        );

        container.replaceChildren();

        if (!rows.length) {
            emptyState(container, "No courses available.");
            return;
        }

        function getCount(course) {
            const value =
                course.total_students ??
                course.enrolled_students ??
                course.student_count ??
                course.enrollment_count;

            if (value == null) {
                throw new Error(
                    "Popular course enrollment field not recognized."
                );
            }

            return number(value);
        }

        const maximum = Math.max(
            1,
            ...rows.map(getCount)
        );

        rows.forEach((course, index) => {
            const count = getCount(course);

            const row = document.createElement("div");
            row.className = "popular-course";

            const rank = document.createElement("div");
            rank.className = "course-rank";
            rank.textContent = course.rank ?? index + 1;

            const content = document.createElement("div");
            content.className = "flex-grow-1";

            const heading = document.createElement("div");
            heading.className =
                "d-flex justify-content-between align-items-center gap-2";

            const name = document.createElement("span");
            name.className = "course-popular-name";
            name.textContent = course.course_name;

            const total = document.createElement("span");
            total.className = "small text-secondary";
            total.textContent = `${count} students`;

            heading.append(name, total);

            const progress = document.createElement("div");
            progress.className = "course-progress";

            const fill = document.createElement("div");
            fill.className = "course-progress-fill";

            fill.style.width =
                `${Math.max(0, Math.min(100, count / maximum * 100))}%`;

            progress.appendChild(fill);
            content.append(heading, progress);
            row.append(rank, content);

            container.appendChild(row);
        });
    }

    // RECENT ACTIVITY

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

    function appendCell(row, value) {
        const cell = document.createElement("td");
        cell.textContent = value ?? "—";
        row.appendChild(cell);
    }

    async function loadRecentActivity() {
        const data = await API.get(
            "/dashboard/recent-activity/?limit=8"
        );

        const rows = listFrom(data, [
            "activities",
            "recent_activity",
            "activity",
            "logs"
        ]);

        const tbody = document.getElementById(
            "recent-activity"
        );

        tbody.replaceChildren();

        if (!rows.length) {
            const row = document.createElement("tr");
            const cell = document.createElement("td");

            cell.colSpan = 4;
            cell.className = "empty-state";
            cell.textContent = "No activity recorded yet.";

            row.appendChild(cell);
            tbody.appendChild(row);
            return;
        }

        rows.forEach(item => {
            const row = document.createElement("tr");

            const actionCell = document.createElement("td");
            const badge = document.createElement("span");

            const action = String(item.action ?? "UNKNOWN");

            badge.className = "activity-action";

            const allowedActions = [
                "create",
                "update",
                "delete",
                "activate",
                "deactivate",
                "reassign",
                "bulk_reassign"
            ];

            if (allowedActions.includes(action.toLowerCase())) {
                badge.classList.add(action.toLowerCase());
            }

            badge.textContent = action.replaceAll("_", " ");

            actionCell.appendChild(badge);
            row.appendChild(actionCell);

            appendCell(row, item.resource_type);
            appendCell(row, item.resource_id);
            appendCell(
                row,
                formatDate(item.created_at ?? item.timestamp)
            );

            tbody.appendChild(row);
        });
    }

    // DASHBOARD CONTROLLER

    async function loadDashboard() {
        if (loading) return;

        loading = true;

        const button = document.getElementById(
            "refresh-dashboard"
        );

        button.disabled = true;

        document.getElementById("page-alert")
            .replaceChildren();

        setText("last-updated", "Refreshing...");

        const sections = [
            ["Statistics", loadStatistics],
            ["Registration trends", loadRegistrationTrends],
            ["Course enrollment", loadEnrollment],
            ["Popular courses", loadPopularCourses],
            ["Recent activity", loadRecentActivity]
        ];

        try {
            const results = await Promise.allSettled(
                sections.map(([, load]) => load())
            );

            const failures = [];

            results.forEach((result, index) => {
                if (result.status === "rejected") {
                    failures.push(sections[index][0]);

                    console.error(
                        sections[index][0],
                        result.reason
                    );
                }
            });

            if (failures.length) {
                showAlert(
                    "Unable to refresh: " +
                    failures.join(", ") +
                    ". Please retry or check the browser console."
                );

                setText(
                    "last-updated",
                    "Partial refresh at " +
                    new Date().toLocaleTimeString()
                );
            } else {
                setText(
                    "last-updated",
                    "Updated at " +
                    new Date().toLocaleTimeString()
                );
            }
        } finally {
            button.disabled = false;
            loading = false;
        }
    }

    async function initialize() {
        const user = await window.authReady;

        if (!user || user.role !== "ADMIN") return;

        document.getElementById("refresh-dashboard")
            .addEventListener("click", loadDashboard);

        document.getElementById("trend-months")
            .addEventListener("change", async () => {
                try {
                    await loadRegistrationTrends();
                } catch (error) {
                    showAlert(error.message);
                }
            });

        await loadDashboard();

        // Refresh from the backend every 60 seconds.
        setInterval(() => {
            if (!document.hidden) {
                loadDashboard();
            }
        }, 60000);
    }

    document.addEventListener(
        "DOMContentLoaded",
        initialize
    );
})();
