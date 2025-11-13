import re
from datetime import datetime

def validate_basotho_phone(phone):
    pattern = r'^\+266\s?\d{4}\s?\d{4}$'
    return bool(re.match(pattern, phone))

def format_basotho_phone(phone):
    digits = re.sub(r'\D', '', phone)
    if digits.startswith('266'):
        digits = digits[3:]
    if len(digits) == 8:
        return f'+266 {digits[:4]} {digits[4:]}'
    return phone

def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_student_id(student_id):
    pattern = r'^[A-Z0-9]{6,12}$'
    return bool(re.match(pattern, student_id.upper()))

def format_datetime(dt_string):
    try:
        dt = datetime.strptime(dt_string, '%Y-%m-%d %H:%M:%S')
        return dt.strftime('%d %b %Y, %I:%M %p')
    except:
        return dt_string

def format_date(date_string):
    try:
        dt = datetime.strptime(date_string, '%Y-%m-%d')
        return dt.strftime('%d %b %Y')
    except:
        return date_string

def get_greeting():
    hour = datetime.now().hour
    if hour < 12:
        return "Good Morning"
    elif hour < 17:
        return "Good Afternoon"
    else:
        return "Good Evening"

def get_support_response(message):
    message_lower = message.lower()
    
    responses = {
        'register': "To register for a module, go to the 'Register for Exams' section, select your department, course, and the modules you want to register for. You'll receive a confirmation code once registered.",
        'exam': "You can view available exams in the 'Register for Exams' section. To register for an exam, select the exam and click register. Your registered exams will appear in 'View Registered Exams'.",
        'password': "To reset your password, please contact the admin at admin@fuma.edu or visit the IT support desk.",
        'course': "To view available courses, go to the Search section and browse all courses. You can also search for specific courses using keywords.",
        'module': "Modules are part of courses. After enrolling in a course, you can register for individual modules. Each module has a unique confirmation code.",
        'login': "If you're having trouble logging in, make sure you're using the correct email and password. Contact admin@fuma.edu if you've forgotten your credentials.",
        'email': "For general inquiries, you can email admin@fuma.edu or use this support system to send a message to faculty or admin.",
        'help': "I'm here to help! You can ask me about:\n- Registering for modules and exams\n- Viewing courses and modules\n- Password reset\n- Login issues\n- General platform questions",
    }
    
    for keyword, response in responses.items():
        if keyword in message_lower:
            return response
    
    return "Thank you for your message. A faculty member or admin will respond to your query shortly. For urgent matters, please email admin@fuma.edu or call +266 5000 0000."

def truncate_text(text, max_length=50):
    if len(text) <= max_length:
        return text
    return text[:max_length] + '...'
