
(() => {
    "use strict";

    const $ = id => document.getElementById(id);

    let loading = false;

    function setText(id, value) {
        $(id).textContent = value ?? "—";
    }

    function formatDate(value) {
        if (!value) return "—";

        const date = new Date(value);

        if (Number.isNaN(date.getTime())) return "—";

        return date.toLocaleDateString("en-IN", {
            day: "2-digit",
            month: "long",
            year: "numeric"
        });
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

    function notify(message, type = "warning") {
        const container = $("page-alert");

        container.replaceChildren();

        const alert = document.createElement("div");

        alert.className = `alert alert-${type}`;
        alert.textContent = message;

        container.appendChild(alert);
    }

    function renderProfile(student) {
        const name = student.full_name || "Student";

        setText(
            "welcome-name",
            `Welcome back, ${name.split(" ")[0]}!`
        );

        setText("student-avatar", initials(name));
        setText("student-name", name);
        setText("student-roll", student.roll_number);
        setText("student-email", student.email);
        setText("student-phone", student.phone || "Not provided");
        setText("student-id", student.student_id);
        setText("student-created", formatDate(student.created_at));

        setText(
            "welcome-status",
            student.is_active
                ? "Active student account"
                : "Inactive student account"
        );

        const status = $("student-status");

        status.textContent = student.is_active
            ? "Active"
            : "Inactive";

        status.className = student.is_active
            ? "text-success"
            : "text-danger";
    }

    function renderCourse(course) {
        setText("assigned-course-name", course.course_name);
        setText("assigned-course-code", course.course_code);
        setText("assigned-course-id", course.course_id);

        setText(
            "assigned-course-duration",
            `${course.course_duration} months`
        );

        setText("enrollment-status", "Assigned");

        $("enrollment-status").className = "text-success";
    }

    function clearProfile() {
        setText("welcome-name", "Welcome back!");
        setText("welcome-status", "Profile unavailable");
        setText("student-avatar", "S");
        setText("student-name", "Profile unavailable");

        for (const id of [
            "student-roll",
            "student-email",
            "student-phone",
            "student-id",
            "student-created",
            "student-status"
        ]) {
            setText(id, "—");
        }
    }

    function clearCourse() {
        setText("assigned-course-name", "Course unavailable");

        for (const id of [
            "assigned-course-code",
            "assigned-course-id",
            "assigned-course-duration",
            "enrollment-status"
        ]) {
            setText(id, "—");
        }
    }

    async function loadPortal() {
        if (loading) return;

        loading = true;

        const button = $("refresh-portal");

        button.disabled = true;

        $("page-alert").replaceChildren();

        try {
            const [profile, course] = await Promise.allSettled([
                API.get("/students/me/"),
                API.get("/courses/my-course/")
            ]);

            const failures = [];

            if (profile.status === "fulfilled") {
                renderProfile(profile.value);
            } else {
                clearProfile();

                failures.push(
                    "Student profile could not be loaded."
                );
            }

            if (course.status === "fulfilled") {
                renderCourse(course.value);
            } else {
                clearCourse();

                failures.push(
                    "Assigned course could not be loaded."
                );
            }

            if (failures.length) {
                notify(
                    failures.join(" ") +
                    " Please refresh or contact your administrator."
                );
            }

        } finally {
            loading = false;
            button.disabled = false;
        }
    }

    async function initialize() {
        const user = await window.authReady;

        if (!user || user.role !== "STUDENT") return;

        $("refresh-portal").addEventListener(
            "click", loadPortal
        );

        await loadPortal();
    }

    document.addEventListener(
        "DOMContentLoaded",
        initialize
    );
})();
