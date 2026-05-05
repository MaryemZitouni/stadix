// ══════════════════════════════
//  DARK MODE
// ══════════════════════════════

function toggleDarkMode() {
    const body  = document.body;
    const isDark = body.classList.toggle('dark');
    localStorage.setItem('darkMode', isDark ? 'on' : 'off');
    updateDarkLabel(isDark);
}

function updateDarkLabel(isDark) {
    const label = document.getElementById('darkLabel');
    if (label) label.textContent = isDark ? '☀️' : '🌙';
}

// Appliquer au chargement
(function () {
    const saved = localStorage.getItem('darkMode');
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;

    if (saved === 'on' || (!saved && prefersDark)) {
        document.body.classList.add('dark');
        updateDarkLabel(true);
    }
})();