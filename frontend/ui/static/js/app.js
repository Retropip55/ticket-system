const root = document.documentElement;

const savedTheme = localStorage.getItem("theme") || "light";

root.dataset.theme = savedTheme;

const themeButton = document.getElementById("themeToggle");

if (themeButton) {
    function updateThemeButton() {
        themeButton.textContent =
            root.dataset.theme === "dark"
                ? "Светлая тема"
                : "Тёмная тема";
    }

    updateThemeButton();

    themeButton.addEventListener("click", () => {
        const theme =
            root.dataset.theme === "dark" ? "light" : "dark";

        root.dataset.theme = theme;

        localStorage.setItem("theme", theme);

        updateThemeButton();
    });
}

document.querySelectorAll(".navigation a").forEach(link => {
    if (link.pathname === window.location.pathname) {
        link.classList.add("active");
    }
});