// ══════════════════════════════════════
//  MAIN JS — Studix
// ══════════════════════════════════════

// Toggle mot de passe
function togglePassword(inputId) {
    const input = document.getElementById(inputId);
    if (input) {
        input.type = input.type === 'password' ? 'text' : 'password';
    }
}

// Auto-fermer les messages après 5 secondes
document.addEventListener('DOMContentLoaded', function () {

    // Messages flash
    const messages = document.querySelectorAll('.message');
    messages.forEach(function (msg) {
        setTimeout(function () {
            msg.style.opacity    = '0';
            msg.style.transition = 'opacity 0.5s';
            setTimeout(() => msg.remove(), 500);
        }, 5000);
    });

    // Animation des chiffres (compteurs)
    animateCounters();

    // Active link highlight
    highlightActiveNav();
});

// Animer les compteurs
function animateCounters() {
    const counters = document.querySelectorAll('.stat-value, .tstat-value');
    counters.forEach(counter => {
        const target = parseFloat(counter.textContent);
        if (isNaN(target) || target === 0) return;

        const isDecimal = counter.textContent.includes('.');
        let current = 0;
        const step  = target / 40;
        const timer = setInterval(() => {
            current += step;
            if (current >= target) {
                current = target;
                clearInterval(timer);
            }
            counter.textContent = isDecimal
                ? current.toFixed(1)
                : Math.floor(current);
        }, 30);
    });
}

// Highlight nav actif
function highlightActiveNav() {
    const path  = window.location.pathname;
    const links = document.querySelectorAll('.nav-link');
    links.forEach(link => {
        if (link.href && link.href.includes(path) && path !== '/') {
            link.classList.add('active');
        }
    });
}

// Confirmation avant suppression
function confirmDelete(message) {
    return confirm(message || 'Êtes-vous sûr de vouloir supprimer ?');
}

// Débloquer audio (pour Pomodoro)
document.addEventListener('click', function initAudio() {
    try {
        const ctx = new (window.AudioContext || window.webkitAudioContext)();
        ctx.resume();
    } catch(e) {}
    document.removeEventListener('click', initAudio);
}, { once: true });