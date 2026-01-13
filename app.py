from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta, timezone
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)  # Enable CORS for Django API to call this service

# Configuration
DJANGO_API_URL = os.getenv('DJANGO_API_URL', 'http://localhost:8000/api')
EMAIL_HOST = os.getenv('EMAIL_HOST', 'smtp.gmail.com')
EMAIL_PORT = int(os.getenv('EMAIL_PORT', 587))
EMAIL_USER = os.getenv('EMAIL_USER', '')
EMAIL_PASSWORD = os.getenv('EMAIL_PASSWORD', '')
EMAIL_FROM = os.getenv('EMAIL_FROM', EMAIL_USER)


def send_email(to_email, subject, body):
    """
    Send an email using SMTP
    """
    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = EMAIL_FROM
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Add body
        msg.attach(MIMEText(body, 'plain'))
        
        # Connect to SMTP server
        server = smtplib.SMTP(EMAIL_HOST, EMAIL_PORT)
        server.starttls()
        server.login(EMAIL_USER, EMAIL_PASSWORD)
        
        # Send email
        text = msg.as_string()
        server.sendmail(EMAIL_FROM, to_email, text)
        server.quit()
        
        return True
    except Exception as e:
        print(f"Error sending email: {str(e)}")
        return False


def fetch_tasks_from_django(token):
    """
    Fetch tasks from Django API
    """
    try:
        headers = {
            'Authorization': f'Bearer {token}'
        }
        response = requests.get(f'{DJANGO_API_URL}/tasks/', headers=headers)
        
        if response.status_code == 200:
            return response.json()
        else:
            return None
    except Exception as e:
        print(f"Error fetching tasks: {str(e)}")
        return None


@app.route('/')
def home():
    """
    Root endpoint - API info
    """
    return jsonify({
        "service": "Flask Notification Service",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "send_notification": "/notify",
            "check_reminders": "/check-reminders"
        }
    })


@app.route('/health')
def health():
    """
    Health check endpoint
    """
    return jsonify({
        "status": "healthy",
        "service": "flask-notification-service",
        "timestamp": datetime.utcnow().isoformat()
    })


@app.route('/notify', methods=['POST'])
def send_notification():
    """
    Send a notification email
    
    Request body:
    {
        "to_email": "user@example.com",
        "subject": "Task Reminder",
        "message": "Your task 'Buy groceries' is due tomorrow"
    }
    """
    data = request.get_json()
    
    # Validate request
    if not data or not all(k in data for k in ['to_email', 'subject', 'message']):
        return jsonify({
            "error": "Missing required fields: to_email, subject, message"
        }), 400
    
    # Send email
    success = send_email(
        to_email=data['to_email'],
        subject=data['subject'],
        body=data['message']
    )
    
    if success:
        return jsonify({
            "status": "success",
            "message": "Notification sent successfully"
        }), 200
    else:
        return jsonify({
            "status": "error",
            "message": "Failed to send notification"
        }), 500


@app.route('/check-reminders', methods=['POST'])
def check_reminders():
    """
    Check for tasks due soon and send reminders
    
    Request body:
    {
        "token": "jwt_token_from_django",
        "user_email": "user@example.com",
        "days_ahead": 1
    }
    """
    data = request.get_json()
    
    # Validate request
    if not data or 'token' not in data or 'user_email' not in data:
        return jsonify({
            "error": "Missing required fields: token, user_email"
        }), 400
    
    token = data['token']
    user_email = data['user_email']
    days_ahead = data.get('days_ahead', 1)
    
    # Fetch tasks from Django API
    tasks = fetch_tasks_from_django(token)
    
    if tasks is None:
        return jsonify({
            "status": "error",
            "message": "Failed to fetch tasks from Django API"
        }), 500
    
    from datetime import timezone

    # Find tasks due soon
    now = datetime.now(timezone.utc)  # Now timezone-aware!
    threshold = now + timedelta(days=days_ahead)
    
    due_soon = []
    for task in tasks:
        if task.get('due_date') and not task.get('completed'):
            due_date = datetime.fromisoformat(task['due_date'].replace('Z', '+00:00'))
            if now < due_date <= threshold:
                due_soon.append(task)
    
    # Send reminder if there are tasks due soon
    if due_soon:
        task_list = '\n'.join([f"- {task['title']}" for task in due_soon])
        subject = f"Task Reminder: {len(due_soon)} task(s) due soon"
        message = f"""
Hello,

You have {len(due_soon)} task(s) due within the next {days_ahead} day(s):

{task_list}

Don't forget to complete them!

Best regards,
Task Manager
        """
        
        success = send_email(user_email, subject, message.strip())
        
        if success:
            return jsonify({
                "status": "success",
                "message": f"Reminder sent for {len(due_soon)} task(s)",
                "tasks_count": len(due_soon)
            }), 200
        else:
            return jsonify({
                "status": "error",
                "message": "Failed to send reminder email"
            }), 500
    else:
        return jsonify({
            "status": "success",
            "message": "No tasks due soon",
            "tasks_count": 0
        }), 200


@app.route('/test-email', methods=['POST'])
def test_email():
    """
    Test email configuration
    
    Request body:
    {
        "to_email": "test@example.com"
    }
    """
    data = request.get_json()
    
    if not data or 'to_email' not in data:
        return jsonify({"error": "Missing to_email field"}), 400
    
    success = send_email(
        to_email=data['to_email'],
        subject="Test Email from Flask Service",
        body="This is a test email from your Flask notification service!"
    )
    
    if success:
        return jsonify({
            "status": "success",
            "message": "Test email sent successfully"
        }), 200
    else:
        return jsonify({
            "status": "error",
            "message": "Failed to send test email. Check your email configuration."
        }), 500


if __name__ == '__main__':
    # Get port from environment or default to 5001
    port = int(os.getenv('PORT', 5001))
    debug = os.getenv('DEBUG', 'True') == 'True'
    
    app.run(host='0.0.0.0', port=port, debug=debug)