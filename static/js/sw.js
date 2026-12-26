// Pulse v2 Custom Service Worker

self.addEventListener('install', (event) => {
    self.skipWaiting();
});

self.addEventListener('activate', (event) => {
    event.waitUntil(self.clients.claim());
});

// Web Push Listener
self.addEventListener('push', (event) => {
    if (!event.data) return;

    try {
        const payload = event.data.json();
        const title = payload.title || 'Pulse v2';
        const options = {
            body: payload.body || '',
            icon: payload.icon || '/static/icons/icon-192.png',
            badge: payload.badge || '/static/icons/badge-72.png',
            data: payload.data || {},
            actions: payload.actions || [
                { action: 'complete', title: 'تکمیل شد' },
                { action: 'snooze_10', title: '۱۰ دقیقه بعد' }
            ],
            dir: 'rtl',
            lang: 'fa',
            vibrate: [200, 100, 200]
        };

        event.waitUntil(self.registration.showNotification(title, options));
    } catch (e) {
        console.error('Error handling push event:', e);
    }
});

// Notification Click & Action Buttons Listener
self.addEventListener('notificationclick', (event) => {
    event.notification.close();
    const action = event.action;
    const data = event.notification.data || {};
    const taskId = data.taskId;

    if (action === 'complete' && taskId) {
        // Quick complete API call in background
        event.waitUntil(
            fetch(`/tasks/${taskId}/toggle/`, {
                method: 'POST',
                headers: { 'X-Requested-With': 'XMLHttpRequest' }
            })
        );
    } else if (action === 'snooze_10' && taskId) {
        // Snooze API call
        event.waitUntil(
            fetch(`/notifications/reminders/${taskId}/snooze/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
                body: 'minutes=10'
            })
        );
    } else {
        // Default: Open or Focus Window
        event.waitUntil(
            clients.matchAll({ type: 'window' }).then((clientList) => {
                for (const client of clientList) {
                    if (client.url === '/' && 'focus' in client) {
                        return client.focus();
                    }
                }
                if (clients.openWindow) {
                    return clients.openWindow('/');
                }
            })
        );
    }
});
