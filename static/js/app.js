// Pulse v2 Client Application Helpers

document.addEventListener('DOMContentLoaded', () => {
    // Auto-focus search on ⌘K / Ctrl+K
    window.addEventListener('keydown', (e) => {
        if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
            e.preventDefault();
            const search = document.querySelector("input[name='search']");
            if (search) search.focus();
        }
    });
});
