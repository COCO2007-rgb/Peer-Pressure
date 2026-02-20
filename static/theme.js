/**
 * Peerlytix - Theme Switcher Logic
 * Manages light / dark mode transitions and persists preference in localStorage.
 */
document.addEventListener('DOMContentLoaded', () => {
    // Initial Theme Setup
    const themeToggleBtn = document.getElementById('themeToggleBtn');
    const themeIcon = themeToggleBtn ? themeToggleBtn.querySelector('i') : document.getElementById('themeIcon');
    const currentTheme = localStorage.getItem('theme');

    if (currentTheme === 'dark') {
        document.body.classList.add('dark-theme');
        if (themeIcon) {
            themeIcon.classList.remove('fa-moon');
            themeIcon.classList.add('fa-sun');
        }
    }
});

function toggleTheme() {
    const themeToggleBtn = document.getElementById('themeToggleBtn');
    const themeIcon = themeToggleBtn ? themeToggleBtn.querySelector('i') : document.getElementById('themeIcon');

    // Add smooth exit transition
    if (themeIcon) {
        themeIcon.style.transition = "all 0.3s ease";
        themeIcon.style.opacity = "0";
        themeIcon.style.transform = "rotate(180deg) scale(0.5)";
    }

    // Wait for exit animation to finish before toggling
    setTimeout(() => {
        document.body.classList.toggle('dark-theme');
        const isDark = document.body.classList.contains('dark-theme');
        localStorage.setItem('theme', isDark ? 'dark' : 'light');

        if (themeIcon) {
            if (isDark) {
                themeIcon.classList.remove('fa-moon');
                themeIcon.classList.add('fa-sun');
            } else {
                themeIcon.classList.remove('fa-sun');
                themeIcon.classList.add('fa-moon');
            }
            // Trigger entry transition
            themeIcon.style.opacity = "1";
            themeIcon.style.transform = "rotate(0deg) scale(1)";
        }
    }, 300);
}
