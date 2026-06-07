/* ═══════════════════════════════════════════════════════════════════════════
   RLES — Custom JavaScript
   ═══════════════════════════════════════════════════════════════════════════ */

document.addEventListener('DOMContentLoaded', function () {

    // ── Auto-dismiss toast messages after 4 seconds ─────────────────────
    const toasts = document.querySelectorAll('.toast.show');
    toasts.forEach(function (toast) {
        const bsToast = new bootstrap.Toast(toast, {
            autohide: true,
            delay: 4000,
        });
        bsToast.show();
    });

    // ── Sidebar toggle (mobile) ─────────────────────────────────────────
    window.toggleSidebar = function () {
        const sidebar = document.getElementById('sidebar');
        const overlay = document.querySelector('.sidebar-overlay');
        if (sidebar) {
            sidebar.classList.toggle('show');
        }
        if (overlay) {
            overlay.classList.toggle('show');
        }
    };

    // ── Confirm before destructive actions ──────────────────────────────
    document.querySelectorAll('[data-confirm]').forEach(function (el) {
        el.addEventListener('click', function (e) {
            if (!confirm(el.getAttribute('data-confirm'))) {
                e.preventDefault();
            }
        });
    });

    // ── Auto-focus first empty input in forms ───────────────────────────
    const firstInput = document.querySelector('form .form-control:not([type="hidden"])');
    if (firstInput && !firstInput.value) {
        firstInput.focus();
    }

});
