# Flask Notification Service

A microservice for sending task reminder emails, built with Flask. Integrates with Django Task Manager API.

## Features

- Send email notifications for tasks
- Check for upcoming task deadlines
- Automatic reminder emails for tasks due soon
- RESTful API design
- Health check endpoint

## Tech Stack

- **Flask** - Web framework
- **Python 3.11+** - Programming language
- **SMTP** - Email sending
- **Requests** - HTTP client for Django API integration

## Endpoints

### Health Check
```
GET /health
```

### Send Notification
```
POST /notify
Body: {
  "to_email": "user@example.com",
  "subject": "Task Reminder",
  "message": "Your task is due soon"
}
```

### Check Reminders
```
POST /check-reminders
Body: {
  "token": "jwt_token_from_django",
  "user_email": "user@example.com",
  "days_ahead": 1
}
```

## Setup

1. Clone repository
2. Create virtual environment:
```bash
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
```
3. Install dependencies:
```bash
   pip install -r requirements.txt
```
4. Configure environment variables in `.env`:
```
   PORT=5001
   DEBUG=True
   DJANGO_API_URL=http://localhost:8000/api
   EMAIL_HOST=smtp.gmail.com
   EMAIL_PORT=587
   EMAIL_USER=your_email@gmail.com
   EMAIL_PASSWORD=your_app_password
```
5. Run the service:
```bash
   python app.py
```

## Architecture

This service communicates with the Django Task Manager API to:
1. Fetch user tasks using JWT authentication
2. Identify tasks due soon
3. Send reminder emails to users

## Environment Variables

- `PORT` - Port to run Flask on (default: 5001)
- `DEBUG` - Debug mode (default: True)
- `DJANGO_API_URL` - URL of Django API
- `EMAIL_HOST` - SMTP server host
- `EMAIL_PORT` - SMTP server port
- `EMAIL_USER` - Email account username
- `EMAIL_PASSWORD` - Email account password
- `EMAIL_FROM` - From address for emails