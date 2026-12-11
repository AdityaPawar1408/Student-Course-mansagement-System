
const API = (() => {
    const BASE_URL = "/api/v1";
    let refreshPromise = null;

    function getAccess() {
        return sessionStorage.getItem("scms_access");
    }

    function getRefresh() {
        return sessionStorage.getItem("scms_refresh");
    }

    function saveTokens(data) {
        if (data.access) {
            sessionStorage.setItem("scms_access", data.access);
        }

        if (data.refresh) {
            sessionStorage.setItem("scms_refresh", data.refresh);
        }
    }

    function clearTokens() {
        sessionStorage.removeItem("scms_access");
        sessionStorage.removeItem("scms_refresh");
        sessionStorage.removeItem("scms_user");
    }

    async function parseResponse(response) {
        if (response.status === 204) return null;

        const type = response.headers.get("content-type") || "";

        if (type.includes("application/json")) {
            return response.json();
        }

        return null;
    }

    async function refreshAccess() {
        if (refreshPromise) return refreshPromise;

        refreshPromise = (async () => {
            const refresh = getRefresh();

            if (!refresh) {
                throw new Error("Session expired.");
            }

            const response = await fetch(
                `${BASE_URL}/auth/refresh/`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({ refresh })
                }
            );

            const data = await parseResponse(response);

            if (!response.ok) {
                throw new Error("Session expired.");
            }

            saveTokens(data);
            return data.access;
        })();

        try {
            return await refreshPromise;
        } finally {
            refreshPromise = null;
        }
    }

    async function request(
        endpoint,
        options = {},
        retry = true
    ) {
        const {
            auth = true,
            ...fetchOptions
        } = options;

        const headers = {
            "Accept": "application/json",
            ...fetchOptions.headers
        };

        if (fetchOptions.body) {
            headers["Content-Type"] = "application/json";
        }

        if (auth && getAccess()) {
            headers.Authorization = `Bearer ${getAccess()}`;
        }

        const response = await fetch(
            `${BASE_URL}${endpoint}`,
            {
                ...fetchOptions,
                headers
            }
        );

        if (response.status === 401 && auth && retry) {
            try {
                await refreshAccess();
            } catch {
                clearTokens();
                window.location.replace("/login/");
                throw new Error("Session expired. Please sign in.");
            }

            return request(endpoint, options, false);
        }

        const data = await parseResponse(response);

        if (!response.ok) {
            const error = new Error(
                typeof data?.detail === "string"
                    ? data.detail
                    : data?.message || "Request failed."
            );

            error.status = response.status;
            error.data = data;
            throw error;
        }

        return data;
    }

    return {
        getAccess,
        getRefresh,
        saveTokens,
        clearTokens,
        request,

        get(endpoint) {
            return request(endpoint);
        },

        post(endpoint, data) {
            return request(endpoint, {
                method: "POST",
                body: JSON.stringify(data)
            });
        },

        patch(endpoint, data) {
            return request(endpoint, {
                method: "PATCH",
                body: JSON.stringify(data)
            });
        },

        put(endpoint, data) {
            return request(endpoint, {
                method: "PUT",
                body: JSON.stringify(data)
            });
        },

        delete(endpoint) {
            return request(endpoint, {
                method: "DELETE"
            });
        }
    };
})();
