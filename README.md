# QueuePro

QueuePro is a modern Appointment Booking and Queue Management System.

## Features

- User registration, login, and logout
- Service-based appointment booking
- Appointment dashboard
- Create, update, cancel, and delete appointments
- Search and filter appointments
- Business-hour scheduling
- Prevention of overlapping appointments
- Modern responsive UI

## Technologies Used

- Python
- Django
- SQLite
- HTMX
- Tailwind CSS
- DaisyUI

## How to Run Locally

```bash
git clone <your-repository-link>
cd queuepro

python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver