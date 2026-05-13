// main.js

document.addEventListener("DOMContentLoaded", function () {

    // ===== ACTIVE SIDEBAR LINKS =====

    const links = document.querySelectorAll(".sidebar a");

    const currentUrl = window.location.href;

    links.forEach(link => {

        const href = link.getAttribute("href");

        if (href && currentUrl.includes(href)) {

            link.classList.add("active");

        }

    });

    // ===== TOPBAR SEARCH =====

    const topbarSearch =
        document.querySelector(".search-box input");

    if (topbarSearch) {

        topbarSearch.addEventListener(
            "keyup",
            function (e) {

                console.log(
                    "Searching for:",
                    e.target.value
                );

            }
        );

    }

    // ===== MOBILE MENU TOGGLE =====

    const menuToggle =
        document.querySelector(".menu-toggle");

    const sidebar =
        document.querySelector(".sidebar");

    if (menuToggle && sidebar) {

        menuToggle.addEventListener(
            "click",
            function () {

                sidebar.classList.toggle("open");

            }
        );

        document.addEventListener(
            "click",
            function (event) {

                if (
                    sidebar.classList.contains("open") &&
                    !sidebar.contains(event.target) &&
                    !menuToggle.contains(event.target)
                ) {

                    sidebar.classList.remove("open");

                }

            }
        );

    }

    // ==================================================
    // ===== DARK MODE SYSTEM (FINAL FIXED VERSION) =====
    // ==================================================

    // ALWAYS restore saved mode globally

    const savedMode =
        localStorage.getItem("darkMode");

    if (savedMode === "enabled") {

        document.body.classList.add("dark-mode");

    }

    // OPTIONAL toggle button

    const darkToggle =
        document.getElementById("darkModeToggle");

    if (darkToggle) {

        // Set correct icon initially

        if (
            document.body.classList.contains("dark-mode")
        ) {

            darkToggle.innerHTML =
                '<span class="material-icons">light_mode</span>';

        } else {

            darkToggle.innerHTML =
                '<span class="material-icons">dark_mode</span>';

        }

        // Toggle functionality

        darkToggle.onclick = function () {

            if (
                document.body.classList.contains("dark-mode")
            ) {

                document.body.classList.remove(
                    "dark-mode"
                );

                localStorage.setItem(
                    "darkMode",
                    "disabled"
                );

                darkToggle.innerHTML =
                    '<span class="material-icons">dark_mode</span>';

            } else {

                document.body.classList.add(
                    "dark-mode"
                );

                localStorage.setItem(
                    "darkMode",
                    "enabled"
                );

                darkToggle.innerHTML =
                    '<span class="material-icons">light_mode</span>';

            }

        };

    }

});