document.addEventListener("DOMContentLoaded", function () {
    const toggleBtn = document.getElementById('toggleSidebarBtn');
    if (!toggleBtn) return;

    const sidebar = document.getElementById('sidebar');
    const mainContent = document.getElementById('mainContent');
    const footer = document.querySelector('footer');

    const toggleSidebarURL = "{{ toggle_sidebar_url|default:'' }}";

    toggleBtn.addEventListener('click', function () {
        sidebar.classList.toggle('hidden');
        mainContent.classList.toggle('full');
        footer.classList.toggle('full');

        // Animate toggle button position
        if (sidebar.classList.contains('hidden')) {
            toggleBtn.style.right = "10px";
        } else {
            toggleBtn.style.right = "-30px";
        }

        if (toggleSidebarURL) {
            fetch(toggleSidebarURL)
                .catch(err => console.log("Sidebar session update failed", err));
        }
    });
});
