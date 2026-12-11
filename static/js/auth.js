
const Auth = (() => {
    let logoutPending = false;

    function redirectByRole(user) {
        if (user.role === "ADMIN") {
            window.location.replace("/dashboard/");
        } else if (user.role === "STUDENT") {
            window.location.replace("/student-portal/");
        } else {
            API.clearTokens();
            window.location.replace("/login/");
        }
    }

    function setText(id, value) {
        const element = document.getElementById(id);

        if (element) {
            element.textContent = value;
        }
    }

    async function login(email, password) {
        const data = await API.request(
            "/auth/login/",
            {
                method: "POST",
                auth: false,
                body: JSON.stringify({ email, password })
            }
        );

        API.saveTokens(data);

        sessionStorage.setItem(
            "scms_user",
            JSON.stringify(data.user)
        );

        redirectByRole(data.user);
    }

    async function initialize() {
        if (!API.getAccess() && !API.getRefresh()) {
            window.location.replace("/login/");
            return null;
        }

        try {
            const user = await API.get("/auth/me/");

            if (!["ADMIN", "STUDENT"].includes(user.role)) {
                throw new Error("Invalid account role.");
            }

            const requiredRole = document.body.dataset.requiredRole;

            if (requiredRole && user.role !== requiredRole) {
                redirectByRole(user);
                return null;
            }

            sessionStorage.setItem(
                "scms_user",
                JSON.stringify(user)
            );

            setText("user-email", user.email);
            setText(
                "user-name",
                user.role === "ADMIN"
                    ? "Administrator"
                    : "Student"
            );

            setText(
                "current-role",
                user.role === "ADMIN" ? "Admin" : "Student"
            );

            setText(
                "user-avatar",
                user.email.charAt(0).toUpperCase()
            );

            document.querySelectorAll("[data-admin-only]")
                .forEach(element => {
                    element.hidden = user.role !== "ADMIN";
                });

            document.querySelectorAll("[data-student-only]")
                .forEach(element => {
                    element.hidden = user.role !== "STUDENT";
                });

            const brand = document.getElementById("brand-link");

            if (brand) {
                brand.href = user.role === "ADMIN"
                    ? "/dashboard/"
                    : "/student-portal/";
            }

            return user;

        } catch {
            API.clearTokens();
            window.location.replace("/login/");
            return null;
        }
    }

    async function logout() {
        if (logoutPending) return;
        logoutPending = true;

        try {
            if (API.getRefresh()) {
                // Obtain a current access token first, if necessary.
                await API.get("/auth/me/");

                await API.request(
                    "/auth/logout/",
                    {
                        method: "POST",
                        body: JSON.stringify({
                            refresh: API.getRefresh()
                        })
                    },
                    false
                );
            }
        } catch {
            // Local sign-out must still work if the API is unavailable.
        } finally {
            API.clearTokens();
            window.location.replace("/login/");
        }
    }

    return {
        login,
        initialize,
        logout,
        redirectByRole
    };
})();
