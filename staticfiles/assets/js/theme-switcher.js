(function () {
    const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    const savedMode = localStorage.getItem("fx-mode");
    const mode = savedMode || (prefersDark ? "dark" : "light");
    const head = document.head;
    const darkCssHref = "/static/assets/css/dark.css";

    function addDarkCss() {
        if (!document.getElementById("dark")) {
            const link = document.createElement("link");
            link.rel = "stylesheet";
            link.href = darkCssHref;
            link.id = "dark";
            head.appendChild(link);
        }
    }

    function removeDarkCss() {
        const darkLink = document.getElementById("dark");
        if (darkLink) {
            darkLink.remove();
        }
    }

    function setSidebarMode(mode) {
        const sidebar = $(".fx-sidebar");
        if (mode === "dark") {
            sidebar.attr("data-mode", "dark");
            $(".fx-tools-item.sidebar[data-sidebar-mode-tool='light']").removeClass("active");
            $(".fx-tools-item.sidebar[data-sidebar-mode-tool='dark']").addClass("active");
        } else {
            sidebar.attr("data-mode", "light");
            $(".fx-tools-item.sidebar[data-sidebar-mode-tool='dark']").removeClass("active");
            $(".fx-tools-item.sidebar[data-sidebar-mode-tool='light']").addClass("active");
        }
    }

    function setHeaderMode(mode) {
        const headerMode = $(".fx-tools-item.header").attr("data-header-mode");
        if (headerMode === "light" && mode === "dark") {
            $(".fx-tools-item.header[data-header-mode='dark']").addClass("active");
            $(".fx-tools-item.header[data-header-mode='light']").removeClass("active");
            $(".fx-header").attr("data-header-mode-tool", "dark");
        }
        if (headerMode === "dark" && mode === "light") {
            $(".fx-tools-item.header[data-header-mode='light']").addClass("active");
            $(".fx-tools-item.header[data-header-mode='dark']").removeClass("active");
            $(".fx-header").attr("data-header-mode-tool", "light");
        }
    }

    function applyTheme(mode) {
        document.body.setAttribute("data-fx-mode", mode);
        localStorage.setItem("fx-mode", mode);

        if (mode === "dark") {
            addDarkCss();
            $(".fx-mode.dark").hide();
            $(".fx-mode.light").css("display", "flex");
        } else {
            removeDarkCss();
            $(".fx-mode.light").hide();
            $(".fx-mode.dark").css("display", "flex");
        }

        setSidebarMode(mode);
        setHeaderMode(mode);

        $(".fx-tools-item.mode[data-fx-mode-tool='light']").removeClass("active");
        $(".fx-tools-item.mode[data-fx-mode-tool='dark']").removeClass("active");
        $(`.fx-tools-item.mode[data-fx-mode-tool='${mode}']`).addClass("active");
    }

    // Initial load
    applyTheme(mode);

    // Toggle buttons
    $(".fx-mode.dark").on("click", () => applyTheme("dark"));
    $(".fx-mode.light").on("click", () => applyTheme("light"));
})();
