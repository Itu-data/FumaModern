import streamlit as st
from streamlit_option_menu import option_menu
from database import Database
from utils import *
from styles import get_custom_css
import pandas as pd
from datetime import datetime, date

st.set_page_config(
    page_title="Student Portal",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown(get_custom_css(), unsafe_allow_html=True)

db = Database()

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'user' not in st.session_state:
    st.session_state.user = None
if 'page' not in st.session_state:
    st.session_state.page = 'login'

def login_page():
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown('<div class="login-container">', unsafe_allow_html=True)
        st.markdown('<h1 class="login-title">🎓 Student Portal</h1>', unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["Login", "Student Registration"])
        
        with tab1:
            st.markdown("### Welcome Back!")
            
            with st.expander("📋 Default Login Credentials"):
                st.markdown("""
                **Admin Account:**
                - Email: `admin@fuma.edu`
                - Password: `admin123`
                
                **Faculty Accounts:**
                - Email: `faculty1@fuma.edu` / `faculty2@fuma.edu` / `faculty3@fuma.edu`
                - Password: `faculty123`
                """)
            
            email = st.text_input("Email", key="login_email", placeholder="Enter your email")
            password = st.text_input("Password", type="password", key="login_password", placeholder="Enter your password")
            
            if st.button("Login", use_container_width=True, type="primary"):
                if email and password:
                    success, user = db.login_user(email, password)
                    if success:
                        st.session_state.logged_in = True
                        st.session_state.user = user
                        st.success(f"Welcome back, {user['full_name']}!")
                        st.rerun()
                    else:
                        st.error("Invalid email or password!")
                else:
                    st.warning("Please fill in all fields!")
        
        with tab2:
            st.markdown("### Create Student Account")
            st.info("📌 Faculty and Admin: Please use your provided credentials to login")
            
            full_name = st.text_input("Full Name", key="reg_name", placeholder="Enter your full name")
            email = st.text_input("Email", key="reg_email", placeholder="Enter your email")
            phone = st.text_input("Phone Number", key="reg_phone", placeholder="+266 5000 0000")
            student_id = st.text_input("Student ID", key="reg_student_id", placeholder="e.g., STU123456")
            
            department = st.selectbox("Department", [
                "Select Department",
                "Computing & IT",
                "Business & Management", 
                "Engineering",
                "Arts & Humanities",
                "Education",
                "Health Sciences",
                "Agriculture",
                "Law"
            ], key="reg_dept")
            
            password = st.text_input("Password", type="password", key="reg_password", placeholder="Enter password (min 6 characters)")
            confirm_password = st.text_input("Confirm Password", type="password", key="reg_confirm", placeholder="Confirm password")
            
            if st.button("Register as Student", use_container_width=True, type="primary"):
                if not all([full_name, email, phone, student_id, password, confirm_password]):
                    st.warning("Please fill in all fields!")
                elif department == "Select Department":
                    st.warning("Please select a department!")
                elif not validate_email(email):
                    st.error("Invalid email format!")
                elif not validate_basotho_phone(phone):
                    st.error("Invalid phone number! Use format: +266 XXXX XXXX")
                elif not validate_student_id(student_id):
                    st.error("Invalid ID format! Use 6-12 alphanumeric characters.")
                elif password != confirm_password:
                    st.error("Passwords do not match!")
                elif len(password) < 6:
                    st.error("Password must be at least 6 characters!")
                else:
                    formatted_phone = format_basotho_phone(phone)
                    success, message = db.register_user(full_name, email, formatted_phone, student_id.upper(), password, 'Student', department)
                    if success:
                        st.success(message)
                        st.info("✅ Registration successful! Please login with your credentials.")
                    else:
                        st.error(message)
        
        st.markdown('</div>', unsafe_allow_html=True)

def student_dashboard():
    st.markdown(f'''
        <div class="main-header">
            <div>
                <p class="greeting-text">{get_greeting()}!</p>
                <p class="user-name">{st.session_state.user['full_name']}</p>
            </div>
            <div>
                <span class="badge badge-info">{st.session_state.user['role']}</span>
                <span class="badge badge-success">{st.session_state.user['department']}</span>
            </div>
        </div>
    ''', unsafe_allow_html=True)
    
    with st.sidebar:
        st.markdown(f"### 👤 {st.session_state.user['full_name']}")
        st.markdown(f"**{st.session_state.user['role']}**")
        st.markdown("---")
        
        unread_count = db.get_unread_count(st.session_state.user['id'])
        messages_label = f"Messages {'(' + str(unread_count) + ')' if unread_count > 0 else ''}"
        
        selected = option_menu(
            menu_title=None,
            options=["Dashboard", "Search", messages_label, "Register for Exams", "View Registered Exams", "Support", "Settings"],
            icons=["house", "search", "envelope", "pencil-square", "calendar-check", "question-circle", "gear"],
            default_index=0,
        )
        
        st.markdown("---")
        if st.button("Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user = None
            st.rerun()
    
    if selected == "Dashboard":
        show_student_dashboard()
    elif selected == "Search":
        show_search_page()
    elif "Messages" in selected:
        show_messages_page()
    elif selected == "Register for Exams":
        show_exam_registration()
    elif selected == "View Registered Exams":
        show_registered_exams()
    elif selected == "Support":
        show_support_page()
    elif selected == "Settings":
        show_settings_page()

def show_student_dashboard():
    col1, col2, col3 = st.columns(3)
    
    enrollments = db.get_user_enrollments(st.session_state.user['id'])
    registered_exams = db.get_registered_exams(st.session_state.user['id'])
    unread_messages = db.get_unread_count(st.session_state.user['id'])
    
    with col1:
        st.markdown(f'''
            <div class="stat-box">
                <div class="stat-number">{len(enrollments)}</div>
                <div class="stat-label">Enrolled Modules</div>
            </div>
        ''', unsafe_allow_html=True)
    
    with col2:
        st.markdown(f'''
            <div class="stat-box">
                <div class="stat-number">{len(registered_exams)}</div>
                <div class="stat-label">Registered Exams</div>
            </div>
        ''', unsafe_allow_html=True)
    
    with col3:
        st.markdown(f'''
            <div class="stat-box">
                <div class="stat-number">{unread_messages}</div>
                <div class="stat-label">Unread Messages</div>
            </div>
        ''', unsafe_allow_html=True)
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="card"><div class="card-title">📚 My Enrolled Modules</div>', unsafe_allow_html=True)
        if enrollments:
            for enrollment in enrollments[:5]:
                st.markdown(f'''
                    <div class="module-card">
                        <h4>{enrollment[5]}</h4>
                        <p><b>Code:</b> {enrollment[6]}</p>
                        <p><b>Course:</b> {enrollment[7]}</p>
                        <p><b>Confirmation Code:</b> <span style="font-weight: 700; color: #667eea;">{enrollment[3]}</span></p>
                    </div>
                ''', unsafe_allow_html=True)
        else:
            st.info("No modules enrolled yet. Go to 'Register for Exams' to enroll!")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="card"><div class="card-title">📅 Upcoming Exams</div>', unsafe_allow_html=True)
        if registered_exams:
            for exam in registered_exams[:5]:
                st.markdown(f'''
                    <div class="exam-card">
                        <h4>{exam[1]}</h4>
                        <p><b>Module:</b> {exam[9]}</p>
                        <p><b>Date:</b> {format_date(exam[3])}</p>
                        <p><b>Time:</b> {exam[4] or 'TBA'}</p>
                        <p><b>Venue:</b> {exam[6] or 'TBA'}</p>
                    </div>
                ''', unsafe_allow_html=True)
        else:
            st.info("No registered exams. Register for exams to see them here!")
        st.markdown('</div>', unsafe_allow_html=True)

def show_search_page():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">🔍 Search Courses, Modules & Exams</div>', unsafe_allow_html=True)
    
    search_query = st.text_input("", placeholder="Search for courses, modules, or exams...", key="search_input")
    
    if search_query:
        results = db.search_items(search_query, st.session_state.user['role'])
        
        if results['courses']:
            st.markdown("### 📚 Courses")
            for course in results['courses']:
                st.markdown(f'''
                    <div class="course-card">
                        <h4>{course[2]} ({course[1]})</h4>
                        <p><b>Department:</b> {course[3]}</p>
                        <p><b>Credits:</b> {course[4]}</p>
                        <p>{course[5]}</p>
                    </div>
                ''', unsafe_allow_html=True)
        
        if results['modules']:
            st.markdown("### 📖 Modules")
            for module in results['modules']:
                st.markdown(f'''
                    <div class="module-card">
                        <h4>{module[2]} ({module[1]})</h4>
                        <p><b>Course:</b> {module[5]}</p>
                        <p>{module[4]}</p>
                    </div>
                ''', unsafe_allow_html=True)
        
        if results['exams']:
            st.markdown("### 📝 Exams")
            for exam in results['exams']:
                st.markdown(f'''
                    <div class="exam-card">
                        <h4>{exam[1]}</h4>
                        <p><b>Module:</b> {exam[9]}</p>
                        <p><b>Course:</b> {exam[10]}</p>
                        <p><b>Date:</b> {format_date(exam[3])}</p>
                        <p><b>Time:</b> {exam[4] or 'TBA'}</p>
                    </div>
                ''', unsafe_allow_html=True)
        
        if not any(results.values()):
            st.info("No results found. Try different keywords!")
    else:
        st.info("Enter a search term to find courses, modules, or exams.")
    
    st.markdown('</div>', unsafe_allow_html=True)

def show_messages_page():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">✉️ Messages</div>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["Inbox", "Send Message"])
    
    with tab1:
        if st.session_state.user['role'] == 'Admin':
            messages = db.get_all_messages_admin()
        else:
            messages = db.get_messages(st.session_state.user['id'])
        
        if messages:
            for msg in messages:
                is_sender = msg[1] == st.session_state.user['id']
                is_read = msg[6] == 1
                
                read_indicator = "✓✓" if is_read else "✓"
                read_class = "message-read" if is_read else "message-unread"
                
                if is_sender:
                    st.markdown(f'''
                        <div class="{read_class}">
                            <p><b>To:</b> {msg[10]} ({msg[11]})</p>
                            <p><b>Subject:</b> {msg[3] or 'No Subject'}</p>
                            <p>{msg[4]}</p>
                            <p class="timestamp">{format_datetime(msg[8])} <span class="blue-tick">{read_indicator}</span></p>
                        </div>
                    ''', unsafe_allow_html=True)
                else:
                    st.markdown(f'''
                        <div class="{read_class}">
                            <p><b>From:</b> {msg[8]} ({msg[9]})</p>
                            <p><b>Subject:</b> {msg[3] or 'No Subject'}</p>
                            <p>{msg[4]}</p>
                            <p class="timestamp">{format_datetime(msg[8])}</p>
                        </div>
                    ''', unsafe_allow_html=True)
                    
                    if not is_read:
                        if st.button(f"Mark as Read", key=f"read_{msg[0]}"):
                            db.mark_message_read(msg[0], st.session_state.user['id'])
                            st.rerun()
                
                st.markdown("---")
        else:
            st.info("No messages yet.")
    
    with tab2:
        if st.session_state.user['role'] == 'Student':
            recipients = db.get_users_by_role('Faculty') + db.get_users_by_role('Admin')
        elif st.session_state.user['role'] == 'Faculty':
            recipients = db.get_users_by_role('Student') + db.get_users_by_role('Admin')
        else:
            recipients = db.get_all_users()
        
        if recipients:
            recipient_options = {f"{r[1]} ({r[2]})": r[0] for r in recipients}
            selected_recipient = st.selectbox("To:", list(recipient_options.keys()))
            subject = st.text_input("Subject:")
            message = st.text_area("Message:", height=150)
            
            if st.button("Send Message", type="primary"):
                if message:
                    receiver_id = recipient_options[selected_recipient]
                    db.send_message(st.session_state.user['id'], receiver_id, subject, message)
                    st.success("Message sent successfully!")
                    st.rerun()
                else:
                    st.warning("Please enter a message!")
        else:
            st.info("No recipients available.")
    
    st.markdown('</div>', unsafe_allow_html=True)

def show_exam_registration():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">📝 Register for Exams</div>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["Enroll in Modules", "Register for Exams"])
    
    with tab1:
        st.markdown("### Enroll in Modules")
        
        courses = db.get_all_courses()
        if courses:
            course_options = {f"{c[2]} ({c[1]})": c[0] for c in courses}
            selected_course = st.selectbox("Select Course:", list(course_options.keys()))
            
            if selected_course:
                course_id = course_options[selected_course]
                modules = db.get_modules_by_course(course_id)
                
                if modules:
                    st.markdown("### Available Modules")
                    for module in modules:
                        col1, col2 = st.columns([3, 1])
                        with col1:
                            st.markdown(f'''
                                <div class="module-card">
                                    <h4>{module[2]} ({module[1]})</h4>
                                    <p>{module[4]}</p>
                                </div>
                            ''', unsafe_allow_html=True)
                        with col2:
                            if st.button("Enroll", key=f"enroll_{module[0]}"):
                                success, result = db.enroll_student(st.session_state.user['id'], module[0])
                                if success:
                                    st.markdown(f'''
                                        <div class="success-message">
                                            <h3>Enrollment Successful!</h3>
                                            <div class="confirmation-code">{result}</div>
                                            <p>Save this confirmation code</p>
                                        </div>
                                    ''', unsafe_allow_html=True)
                                    st.rerun()
                                else:
                                    st.error(result)
                else:
                    st.info("No modules available for this course.")
        else:
            st.info("No courses available.")
    
    with tab2:
        st.markdown("### Register for Exams")
        
        available_exams = db.get_available_exams(st.session_state.user['id'])
        
        if available_exams:
            for exam in available_exams:
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.markdown(f'''
                        <div class="exam-card">
                            <h4>{exam[1]}</h4>
                            <p><b>Module:</b> {exam[9]} ({exam[10]})</p>
                            <p><b>Course:</b> {exam[11]}</p>
                            <p><b>Date:</b> {format_date(exam[3])}</p>
                            <p><b>Time:</b> {exam[4] or 'TBA'}</p>
                            <p><b>Duration:</b> {exam[5] or 'TBA'}</p>
                            <p><b>Venue:</b> {exam[6] or 'TBA'}</p>
                        </div>
                    ''', unsafe_allow_html=True)
                with col2:
                    if st.button("Register", key=f"register_{exam[0]}"):
                        success, message = db.register_for_exam(st.session_state.user['id'], exam[0])
                        if success:
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)
        else:
            st.info("No exams available. Enroll in modules first!")
    
    st.markdown('</div>', unsafe_allow_html=True)

def show_registered_exams():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">📅 My Registered Exams</div>', unsafe_allow_html=True)
    
    registered_exams = db.get_registered_exams(st.session_state.user['id'])
    
    if registered_exams:
        for exam in registered_exams:
            status_class = "badge-success" if exam[13] == 'registered' else "badge-warning"
            st.markdown(f'''
                <div class="exam-card">
                    <div style="display: flex; justify-content: space-between; align-items: start;">
                        <div>
                            <h3>{exam[1]}</h3>
                            <p><b>Module:</b> {exam[9]} ({exam[10]})</p>
                            <p><b>Course:</b> {exam[11]}</p>
                            <p><b>Date:</b> {format_date(exam[3])}</p>
                            <p><b>Time:</b> {exam[4] or 'TBA'}</p>
                            <p><b>Duration:</b> {exam[5] or 'TBA'}</p>
                            <p><b>Venue:</b> {exam[6] or 'TBA'}</p>
                            <p><b>Registered:</b> {format_datetime(exam[12])}</p>
                        </div>
                        <span class="badge {status_class}">{exam[13].upper()}</span>
                    </div>
                </div>
            ''', unsafe_allow_html=True)
    else:
        st.info("You haven't registered for any exams yet. Go to 'Register for Exams' to register!")
    
    st.markdown('</div>', unsafe_allow_html=True)

def show_support_page():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">💬 Customer Support</div>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["My Tickets", "AI Support Bot"])
    
    with tab1:
        st.markdown("### Submit a Support Ticket")
        subject = st.text_input("Subject:", key="support_subject")
        message = st.text_area("Describe your issue:", height=150, key="support_message")
        
        if st.button("Submit Ticket", type="primary"):
            if subject and message:
                ticket_id = db.create_support_ticket(st.session_state.user['id'], subject, message)
                st.success(f"Ticket #{ticket_id} created successfully! Faculty/Admin will respond soon.")
                st.rerun()
            else:
                st.warning("Please fill in all fields!")
        
        st.markdown("---")
        st.markdown("### My Support Tickets")
        
        tickets = db.get_support_tickets(st.session_state.user['id'], st.session_state.user['role'])
        
        if tickets:
            for ticket in tickets:
                status_class = "badge-success" if ticket[3] == 'open' else "badge-warning"
                
                with st.expander(f"Ticket #{ticket[0]}: {ticket[1]} - {ticket[3].upper()}"):
                    st.markdown(f"**Status:** {ticket[3].upper()}")
                    st.markdown(f"**Created:** {format_datetime(ticket[7])}")
                    st.markdown(f"**Message:** {ticket[2]}")
                    
                    responses = db.get_ticket_responses(ticket[0])
                    
                    if responses:
                        st.markdown("---")
                        st.markdown("**Responses:**")
                        for response in responses:
                            st.markdown(f'''
                                <div class="support-bot">
                                    <p><b>{response[4]} ({response[5]}):</b></p>
                                    <p>{response[3]}</p>
                                    <p class="timestamp">{format_datetime(response[1])}</p>
                                </div>
                            ''', unsafe_allow_html=True)
                    
                    if st.session_state.user['role'] in ['Faculty', 'Admin']:
                        response_text = st.text_area("Add Response:", key=f"response_{ticket[0]}")
                        if st.button("Send Response", key=f"send_{ticket[0]}"):
                            if response_text:
                                db.add_ticket_response(ticket[0], st.session_state.user['id'], response_text)
                                st.success("Response sent!")
                                st.rerun()
        else:
            st.info("No support tickets yet.")
    
    with tab2:
        st.markdown("### 🤖 AI Support Assistant")
        st.info("Ask me anything about the platform!")
        
        user_question = st.text_input("Your question:", key="ai_support")
        
        if st.button("Ask", type="primary"):
            if user_question:
                response = get_support_response(user_question)
                st.markdown(f'''
                    <div class="user-message">
                        <p><b>You:</b> {user_question}</p>
                    </div>
                    <div class="support-bot">
                        <p><b>AI Assistant:</b></p>
                        <p>{response}</p>
                    </div>
                ''', unsafe_allow_html=True)
            else:
                st.warning("Please enter a question!")
        
        st.markdown("---")
        st.markdown("### Common Questions")
        st.markdown("""
        - How do I register for a module?
        - How do I register for exams?
        - How can I reset my password?
        - How do I view my registered exams?
        - How do I contact faculty or admin?
        """)
    
    st.markdown('</div>', unsafe_allow_html=True)

def show_settings_page():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">⚙️ Settings</div>', unsafe_allow_html=True)
    
    st.markdown("### Account Information")
    st.markdown(f"**Name:** {st.session_state.user['full_name']}")
    st.markdown(f"**Email:** {st.session_state.user['email']}")
    st.markdown(f"**Phone:** {st.session_state.user['phone']}")
    st.markdown(f"**Role:** {st.session_state.user['role']}")
    st.markdown(f"**Department:** {st.session_state.user['department']}")
    
    st.markdown("---")
    st.markdown("### Quick Actions")
    
    if st.button("📧 Contact Admin"):
        st.info("Email: admin@fuma.edu | Phone: +266 5000 0000")
    
    st.markdown('</div>', unsafe_allow_html=True)

def faculty_dashboard():
    st.markdown(f'''
        <div class="main-header">
            <div>
                <p class="greeting-text">{get_greeting()}!</p>
                <p class="user-name">{st.session_state.user['full_name']}</p>
            </div>
            <div>
                <span class="badge badge-info">{st.session_state.user['role']}</span>
                <span class="badge badge-success">{st.session_state.user['department']}</span>
            </div>
        </div>
    ''', unsafe_allow_html=True)
    
    with st.sidebar:
        st.markdown(f"### 👨‍🏫 {st.session_state.user['full_name']}")
        st.markdown(f"**{st.session_state.user['role']}**")
        st.markdown("---")
        
        unread_count = db.get_unread_count(st.session_state.user['id'])
        messages_label = f"Messages {'(' + str(unread_count) + ')' if unread_count > 0 else ''}"
        
        selected = option_menu(
            menu_title=None,
            options=["Dashboard", "Create Exam", "View Exams", messages_label, "Student Enrollments", "Support Tickets", "Settings"],
            icons=["house", "plus-circle", "calendar", "envelope", "people", "question-circle", "gear"],
            default_index=0,
        )
        
        st.markdown("---")
        if st.button("Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user = None
            st.rerun()
    
    if selected == "Dashboard":
        show_faculty_dashboard_home()
    elif selected == "Create Exam":
        show_create_exam()
    elif selected == "View Exams":
        show_view_exams()
    elif "Messages" in selected:
        show_messages_page()
    elif selected == "Student Enrollments":
        show_student_enrollments()
    elif selected == "Support Tickets":
        show_support_tickets_faculty()
    elif selected == "Settings":
        show_settings_page()

def show_faculty_dashboard_home():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">📊 Faculty Dashboard</div>', unsafe_allow_html=True)
    
    st.markdown("### Welcome to the Faculty Portal")
    st.info("Use the sidebar to create exams, view student enrollments, and manage messages.")
    
    st.markdown('</div>', unsafe_allow_html=True)

def show_create_exam():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">➕ Create New Exam</div>', unsafe_allow_html=True)
    
    modules = db.get_all_modules()
    
    if modules:
        module_options = {f"{m[2]} ({m[1]}) - {m[5]}": m[0] for m in modules}
        selected_module = st.selectbox("Select Module:", list(module_options.keys()))
        
        exam_name = st.text_input("Exam Name:", placeholder="e.g., Mid-Term Exam, Final Exam")
        exam_date = st.date_input("Exam Date:", min_value=date.today())
        exam_time = st.time_input("Exam Time:")
        duration = st.text_input("Duration:", placeholder="e.g., 2 hours, 3 hours")
        venue = st.text_input("Venue:", placeholder="e.g., Hall A, Room 101")
        
        if st.button("Create Exam", type="primary"):
            if exam_name:
                module_id = module_options[selected_module]
                time_str = exam_time.strftime("%H:%M")
                success, message = db.create_exam(exam_name, module_id, exam_date, time_str, duration, venue, st.session_state.user['id'])
                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)
            else:
                st.warning("Please enter an exam name!")
    else:
        st.info("No modules available. Contact admin to add modules.")
    
    st.markdown('</div>', unsafe_allow_html=True)

def show_view_exams():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">📅 All Exams</div>', unsafe_allow_html=True)
    
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT e.*, m.module_name, m.module_code, c.course_name, u.full_name as creator
        FROM exams e
        JOIN modules m ON e.module_id = m.id
        JOIN courses c ON m.course_id = c.id
        LEFT JOIN users u ON e.created_by = u.id
        ORDER BY e.exam_date DESC
    ''')
    exams = cursor.fetchall()
    conn.close()
    
    if exams:
        for exam in exams:
            st.markdown(f'''
                <div class="exam-card">
                    <h4>{exam[1]}</h4>
                    <p><b>Module:</b> {exam[9]} ({exam[10]})</p>
                    <p><b>Course:</b> {exam[11]}</p>
                    <p><b>Date:</b> {format_date(exam[3])}</p>
                    <p><b>Time:</b> {exam[4] or 'TBA'}</p>
                    <p><b>Duration:</b> {exam[5] or 'TBA'}</p>
                    <p><b>Venue:</b> {exam[6] or 'TBA'}</p>
                    <p><b>Created by:</b> {exam[12] or 'Unknown'}</p>
                </div>
            ''', unsafe_allow_html=True)
    else:
        st.info("No exams created yet.")
    
    st.markdown('</div>', unsafe_allow_html=True)

def show_student_enrollments():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">👥 Student Enrollments</div>', unsafe_allow_html=True)
    
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT u.full_name, u.email, u.student_id, m.module_name, m.module_code, 
               c.course_name, e.enrolled_at, e.confirmation_code
        FROM enrollments e
        JOIN users u ON e.user_id = u.id
        JOIN modules m ON e.module_id = m.id
        JOIN courses c ON m.course_id = c.id
        WHERE e.status = 'active'
        ORDER BY e.enrolled_at DESC
    ''')
    enrollments = cursor.fetchall()
    conn.close()
    
    if enrollments:
        df = pd.DataFrame(enrollments, columns=['Student Name', 'Email', 'Student ID', 'Module', 'Module Code', 'Course', 'Enrolled Date', 'Confirmation Code'])
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No student enrollments yet.")
    
    st.markdown('</div>', unsafe_allow_html=True)

def show_support_tickets_faculty():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">🎫 Support Tickets</div>', unsafe_allow_html=True)
    
    tickets = db.get_support_tickets(role=st.session_state.user['role'])
    
    if tickets:
        for ticket in tickets:
            status_class = "badge-success" if ticket[3] == 'open' else "badge-warning"
            
            with st.expander(f"Ticket #{ticket[0]}: {ticket[1]} - {ticket[3].upper()} - From: {ticket[7]}"):
                st.markdown(f"**Student:** {ticket[7]} ({ticket[9]})")
                st.markdown(f"**Email:** {ticket[8]}")
                st.markdown(f"**Status:** {ticket[3].upper()}")
                st.markdown(f"**Created:** {format_datetime(ticket[6])}")
                st.markdown(f"**Message:** {ticket[2]}")
                
                responses = db.get_ticket_responses(ticket[0])
                
                if responses:
                    st.markdown("---")
                    st.markdown("**Responses:**")
                    for response in responses:
                        st.markdown(f'''
                            <div class="support-bot">
                                <p><b>{response[4]} ({response[5]}):</b></p>
                                <p>{response[3]}</p>
                                <p class="timestamp">{format_datetime(response[1])}</p>
                            </div>
                        ''', unsafe_allow_html=True)
                
                response_text = st.text_area("Add Response:", key=f"response_{ticket[0]}")
                if st.button("Send Response", key=f"send_{ticket[0]}"):
                    if response_text:
                        db.add_ticket_response(ticket[0], st.session_state.user['id'], response_text)
                        st.success("Response sent!")
                        st.rerun()
    else:
        st.info("No support tickets.")
    
    st.markdown('</div>', unsafe_allow_html=True)

def admin_dashboard():
    st.markdown(f'''
        <div class="main-header">
            <div>
                <p class="greeting-text">{get_greeting()}!</p>
                <p class="user-name">{st.session_state.user['full_name']}</p>
            </div>
            <div>
                <span class="badge badge-danger">{st.session_state.user['role']}</span>
                <span class="badge badge-success">{st.session_state.user['department']}</span>
            </div>
        </div>
    ''', unsafe_allow_html=True)
    
    with st.sidebar:
        st.markdown(f"### 👨‍💼 {st.session_state.user['full_name']}")
        st.markdown(f"**{st.session_state.user['role']}**")
        st.markdown("---")
        
        unread_count = db.get_unread_count(st.session_state.user['id'])
        messages_label = f"Messages {'(' + str(unread_count) + ')' if unread_count > 0 else ''}"
        
        selected = option_menu(
            menu_title=None,
            options=["Dashboard", "Manage Courses", "Manage Modules", "Manage Users", messages_label, "All Support Tickets", "Settings"],
            icons=["house", "book", "bookmark", "people", "envelope", "question-circle", "gear"],
            default_index=0,
        )
        
        st.markdown("---")
        if st.button("Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user = None
            st.rerun()
    
    if selected == "Dashboard":
        show_admin_dashboard_home()
    elif selected == "Manage Courses":
        show_manage_courses()
    elif selected == "Manage Modules":
        show_manage_modules()
    elif selected == "Manage Users":
        show_manage_users()
    elif "Messages" in selected:
        show_messages_page()
    elif selected == "All Support Tickets":
        show_support_tickets_faculty()
    elif selected == "Settings":
        show_settings_page()

def show_admin_dashboard_home():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">📊 Admin Dashboard</div>', unsafe_allow_html=True)
    
    conn = db.get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM users WHERE role='Student'")
    student_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM users WHERE role='Faculty'")
    faculty_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM courses")
    course_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM modules")
    module_count = cursor.fetchone()[0]
    
    conn.close()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f'''
            <div class="stat-box">
                <div class="stat-number">{student_count}</div>
                <div class="stat-label">Students</div>
            </div>
        ''', unsafe_allow_html=True)
    
    with col2:
        st.markdown(f'''
            <div class="stat-box">
                <div class="stat-number">{faculty_count}</div>
                <div class="stat-label">Faculty</div>
            </div>
        ''', unsafe_allow_html=True)
    
    with col3:
        st.markdown(f'''
            <div class="stat-box">
                <div class="stat-number">{course_count}</div>
                <div class="stat-label">Courses</div>
            </div>
        ''', unsafe_allow_html=True)
    
    with col4:
        st.markdown(f'''
            <div class="stat-box">
                <div class="stat-number">{module_count}</div>
                <div class="stat-label">Modules</div>
            </div>
        ''', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

def show_manage_courses():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">📚 Manage Courses</div>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["Add Course", "View Courses"])
    
    with tab1:
        st.markdown("### Add New Course")
        course_code = st.text_input("Course Code:", placeholder="e.g., CS101")
        course_name = st.text_input("Course Name:", placeholder="e.g., Computer Science")
        department = st.text_input("Department:", placeholder="e.g., Computing")
        credits = st.number_input("Credits:", min_value=1, max_value=6, value=3)
        description = st.text_area("Description:")
        
        if st.button("Add Course", type="primary"):
            if course_code and course_name and department:
                success, message = db.add_course(course_code.upper(), course_name, department, credits, description, st.session_state.user['id'])
                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)
            else:
                st.warning("Please fill in all required fields!")
    
    with tab2:
        courses = db.get_all_courses()
        if courses:
            for course in courses:
                st.markdown(f'''
                    <div class="course-card">
                        <h4>{course[2]} ({course[1]})</h4>
                        <p><b>Department:</b> {course[3]}</p>
                        <p><b>Credits:</b> {course[4]}</p>
                        <p>{course[5]}</p>
                    </div>
                ''', unsafe_allow_html=True)
        else:
            st.info("No courses yet.")
    
    st.markdown('</div>', unsafe_allow_html=True)

def show_manage_modules():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">📖 Manage Modules</div>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["Add Module", "View Modules"])
    
    with tab1:
        st.markdown("### Add New Module")
        
        courses = db.get_all_courses()
        if courses:
            course_options = {f"{c[2]} ({c[1]})": c[0] for c in courses}
            selected_course = st.selectbox("Select Course:", list(course_options.keys()))
            
            module_code = st.text_input("Module Code:", placeholder="e.g., CS101-M1")
            module_name = st.text_input("Module Name:", placeholder="e.g., Programming Fundamentals")
            description = st.text_area("Description:")
            
            if st.button("Add Module", type="primary"):
                if module_code and module_name:
                    course_id = course_options[selected_course]
                    success, message = db.add_module(module_code.upper(), module_name, course_id, description)
                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)
                else:
                    st.warning("Please fill in all required fields!")
        else:
            st.info("Please add courses first before adding modules.")
    
    with tab2:
        modules = db.get_all_modules()
        if modules:
            for module in modules:
                st.markdown(f'''
                    <div class="module-card">
                        <h4>{module[2]} ({module[1]})</h4>
                        <p><b>Course:</b> {module[5]} ({module[6]})</p>
                        <p>{module[4]}</p>
                    </div>
                ''', unsafe_allow_html=True)
        else:
            st.info("No modules yet.")
    
    st.markdown('</div>', unsafe_allow_html=True)

def show_manage_users():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">👥 Manage Users</div>', unsafe_allow_html=True)
    
    users = db.get_all_users()
    
    if users:
        df = pd.DataFrame(users, columns=['ID', 'Full Name', 'Email', 'Role', 'Department', 'Created At'])
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No users found.")
    
    st.markdown('</div>', unsafe_allow_html=True)

def main():
    if not st.session_state.logged_in:
        login_page()
    else:
        if st.session_state.user['role'] == 'Student':
            student_dashboard()
        elif st.session_state.user['role'] == 'Faculty':
            faculty_dashboard()
        elif st.session_state.user['role'] == 'Admin':
            admin_dashboard()

if __name__ == "__main__":
    main()
