# Pulse v2 — Personal Control Center

**Pulse v2** is a single-user, production-ready Personal Task & Finance Management PWA engineered for zero-friction speed, sub-second daily reviews, absolute data persistence, complete Persian/Jalali & English/Gregorian calendar dual-support, and Web Push notifications.

---

## 🚀 Key Features

- **Sub-Second Daily Review & Reactive UI**: Server-driven reactive interface powered by **Django MVT + HTMX + Alpine.js + Tailwind CSS (RTL)** without full page reloads.
- **Persian/Jalali & Gregorian Dual-Calendar**: High-precision calendar calculations starting Saturday as index 0 in Jalali mode with Persian digits (`۰-۹`) and month names (فروردین ... اسفند).
- **Virtual Recurrence Engine**: Evaluates recurring task rules (`daily`, `weekday`, `weekly`, `monthly`, `custom`) on the fly for requested date ranges without database bloat.
- **Personal Finance & Cashflow Tracking**: Direct expense & income logging, monthly inflow/outflow ledger, category distribution metrics, and net savings analytics.
- **Smart Insights Engine**: Automated alerts on overdue tasks, daily spending velocity vs monthly average, and category allocation ratios.
- **Web Push Notifications (VAPID)**: Background push notifications with interactive action buttons (`تکمیل شد`, `۱۰ دقیقه بعد`) and quiet-hours evaluation.
- **Progressive Disclosure Quick Add Drawer**: Compact 1-line quick entry or expandable rich drawer (subtasks checklist, reminders, focus levels, recurring rules).
- **LocalStorage Migration Tool**: Import legacy v1 JSON backups directly into SQL database records.

---

## 🛠️ Tech Stack & Architecture

- **Backend**: Python 3.12+ / Django 5+ / PostgreSQL or SQLite / `django-htmx`
- **Calendar & i18n**: `jdatetime` (Jalali calculations), custom Django template filters
- **Push & Notifications**: `pywebpush` (VAPID protocol), custom Service Worker (`sw.js`)
- **Frontend & Reactivity**: HTMX 1.9+, Alpine.js 3+, Tailwind CSS (RTL), Vazirmatn & Inter typography
- **PWA**: Web App Manifest (`manifest.json`), Standalone display mode

---

## 📁 Project Structure

```
Pulse/
├── config/                  # Django project configuration
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── apps/
│   ├── accounts/            # User model, authentication, preferences & settings
│   ├── tasks/               # Tasks, subtasks, categories, virtual recurrence engine
│   ├── finance/             # Transactions, accounts, categories, reminders
│   ├── notifications/       # VAPID web-push, reminder evaluator, logs
│   └── migration/           # LocalStorage JSON import & legacy sync
├── templates/               # Django Templates
│   ├── base.html
│   ├── components/          # Reusable UI components (Quick Add Drawer, Notifications)
│   ├── tasks/
│   │   ├── dashboard.html
│   │   ├── tasks.html
│   │   └── partials/        # HTMX partial fragments (task_row, task_list)
│   ├── finance/
│   │   ├── overview.html
│   │   └── partials/        # HTMX transaction fragments
│   ├── calendar/
│   │   └── view.html
│   └── settings/
│       └── preferences.html
├── static/
│   ├── js/
│   │   ├── sw.js            # PWA Service Worker & Web Push action handlers
│   │   └── app.js           # Client helper scripts & keyboard shortcuts
│   ├── css/
│   │   ├── input.css        # Tailwind CSS input styles
│   │   └── output.css
│   ├── manifest.json        # PWA Web App Manifest
│   └── icons/               # PWA App Icons
├── manage.py
├── requirements.txt
└── seed_demo_data.py
```

---

## ⚡ Quick Start & Deployment

### روش ۱: اجرای خودکار با یک کلیک (توصیه‌شده)

- **ویندوز (Windows)**:
  فایل `run.bat` (یا `run.ps1`) را اجرا کنید. همه چیز (ایجاد venv، نصب پکیج‌ها، دیتابیس، مایگریشن‌ها و یوزر دمو) خودکار انجام شده و برنامه در مرورگر باز می‌شود.

- **لینوکس / مک (Linux / macOS)**:
  ```bash
  chmod +x run.sh
  ./run.sh
  ```

---

### روش ۲: اجرای با داکر (Docker & Docker Compose)

فقط یک دستور زیر را اجرا کنید:
```bash
docker compose up -d --build
```
سپس به آدرس **http://127.0.0.1:8000** بروید.

---

### روش ۳: اجرای دستی
```bash
python -m venv .venv
# فعال‌سازی venv:
.\.venv\Scripts\activate   # ویندوز
source .venv/bin/activate  # لینوکس/مک

pip install -r requirements.txt
python manage.py migrate
python seed_demo_data.py
python manage.py runserver
```

> **اطلاعات حساب پیش‌فرض دمو و پنل ادمین:**
> - **نام کاربری**: `demo`
> - **کلمه عبور**: `demo1234`
> - **پنل ادمین**: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)

---

## ⌨️ Keyboard Shortcuts

- <kbd>⌘</kbd> + <kbd>N</kbd> / <kbd>Ctrl</kbd> + <kbd>N</kbd>: Open Quick Add Drawer
- <kbd>⌘</kbd> + <kbd>K</kbd> / <kbd>Ctrl</kbd> + <kbd>K</kbd>: Focus Global Search Bar
