import sqlite3
import bcrypt
from datetime import datetime
import random
import string

class Database:
    def __init__(self, db_name='fuma_education.db'):
        self.db_name = db_name
        self.init_database()
    
    def get_connection(self):
        return sqlite3.connect(self.db_name, check_same_thread=False)
    
    def init_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                phone TEXT,
                student_id TEXT UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('Student', 'Faculty', 'Admin')),
                department TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_code TEXT UNIQUE NOT NULL,
                course_name TEXT NOT NULL,
                department TEXT NOT NULL,
                credits INTEGER,
                description TEXT,
                created_by INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (created_by) REFERENCES users(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS modules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                module_code TEXT UNIQUE NOT NULL,
                module_name TEXT NOT NULL,
                course_id INTEGER NOT NULL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (course_id) REFERENCES courses(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS enrollments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                module_id INTEGER NOT NULL,
                confirmation_code TEXT,
                enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'active',
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (module_id) REFERENCES modules(id),
                UNIQUE(user_id, module_id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS exams (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                exam_name TEXT NOT NULL,
                module_id INTEGER NOT NULL,
                exam_date DATE NOT NULL,
                exam_time TEXT,
                duration TEXT,
                venue TEXT,
                created_by INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (module_id) REFERENCES modules(id),
                FOREIGN KEY (created_by) REFERENCES users(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS exam_registrations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                exam_id INTEGER NOT NULL,
                registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'registered',
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (exam_id) REFERENCES exams(id),
                UNIQUE(user_id, exam_id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender_id INTEGER NOT NULL,
                receiver_id INTEGER NOT NULL,
                subject TEXT,
                message TEXT NOT NULL,
                parent_message_id INTEGER,
                read_status INTEGER DEFAULT 0,
                read_at TIMESTAMP,
                sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (sender_id) REFERENCES users(id),
                FOREIGN KEY (receiver_id) REFERENCES users(id),
                FOREIGN KEY (parent_message_id) REFERENCES messages(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS support_tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                subject TEXT NOT NULL,
                message TEXT NOT NULL,
                status TEXT DEFAULT 'open',
                priority TEXT DEFAULT 'normal',
                assigned_to INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (assigned_to) REFERENCES users(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ticket_responses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_id INTEGER NOT NULL,
                responder_id INTEGER NOT NULL,
                response TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (ticket_id) REFERENCES support_tickets(id),
                FOREIGN KEY (responder_id) REFERENCES users(id)
            )
        ''')
        
        conn.commit()
        
        self.create_default_data(cursor)
        
        conn.commit()
        conn.close()
    
    def create_default_data(self, cursor):
        cursor.execute("SELECT COUNT(*) FROM users WHERE role='Admin'")
        if cursor.fetchone()[0] == 0:
            admin_password = bcrypt.hashpw('admin123'.encode('utf-8'), bcrypt.gensalt())
            cursor.execute('''
                INSERT INTO users (full_name, email, phone, student_id, password_hash, role, department)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', ('Admin User', 'admin@fuma.edu', '+266 5000 0000', 'ADM001', admin_password, 'Admin', 'Administration'))
        
        cursor.execute("SELECT COUNT(*) FROM users WHERE role='Faculty'")
        if cursor.fetchone()[0] == 0:
            faculty_accounts = [
                ('Dr. Mpho Lesotho', 'faculty1@fuma.edu', '+266 5001 0001', 'FAC001', 'Computing & IT'),
                ('Prof. Thabo Molapo', 'faculty2@fuma.edu', '+266 5001 0002', 'FAC002', 'Business & Management'),
                ('Dr. Lineo Moshoeshoe', 'faculty3@fuma.edu', '+266 5001 0003', 'FAC003', 'Engineering'),
            ]
            faculty_password = bcrypt.hashpw('faculty123'.encode('utf-8'), bcrypt.gensalt())
            for name, email, phone, fac_id, dept in faculty_accounts:
                cursor.execute('''
                    INSERT INTO users (full_name, email, phone, student_id, password_hash, role, department)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (name, email, phone, fac_id, faculty_password, 'Faculty', dept))
        
        cursor.execute("SELECT COUNT(*) FROM courses")
        if cursor.fetchone()[0] == 0:
            courses = [
                ('CS101', 'Computer Science', 'Computing', 4, 'Introduction to Computer Science'),
                ('IT201', 'Information Technology', 'Computing', 4, 'Advanced IT Concepts'),
                ('BUS101', 'Business Management', 'Business', 3, 'Fundamentals of Business'),
                ('ENG101', 'English Literature', 'Arts', 3, 'Introduction to English Literature'),
            ]
            cursor.executemany('''
                INSERT INTO courses (course_code, course_name, department, credits, description)
                VALUES (?, ?, ?, ?, ?)
            ''', courses)
            
            modules = [
                ('CS101-M1', 'Programming Fundamentals', 1, 'Learn Python, Java, and C++'),
                ('CS101-M2', 'Data Structures', 1, 'Arrays, Lists, Trees, and Graphs'),
                ('CS101-M3', 'Algorithms', 1, 'Sorting, Searching, and Optimization'),
                ('IT201-M1', 'Cloud Computing', 2, 'AWS, Azure, and Google Cloud'),
                ('IT201-M2', 'Cryptography & Network Security', 2, 'Encryption and Security Protocols'),
                ('IT201-M3', 'Database Management', 2, 'SQL and NoSQL Databases'),
                ('BUS101-M1', 'Business Strategy', 3, 'Strategic Planning and Analysis'),
                ('ENG101-M1', 'Poetry Analysis', 4, 'Understanding Poetic Forms'),
            ]
            cursor.executemany('''
                INSERT INTO modules (module_code, module_name, course_id, description)
                VALUES (?, ?, ?, ?)
            ''', modules)
    
    def register_user(self, full_name, email, phone, student_id, password, role, department=''):
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
            
            cursor.execute('''
                INSERT INTO users (full_name, email, phone, student_id, password_hash, role, department)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (full_name, email, phone, student_id, password_hash, role, department))
            
            conn.commit()
            conn.close()
            return True, "Registration successful!"
        except sqlite3.IntegrityError as e:
            if 'email' in str(e):
                return False, "Email already exists!"
            elif 'student_id' in str(e):
                return False, "Student ID already exists!"
            return False, "Registration failed!"
    
    def login_user(self, email, password):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
        user = cursor.fetchone()
        conn.close()
        
        if user and bcrypt.checkpw(password.encode('utf-8'), user[5]):
            return True, {
                'id': user[0],
                'full_name': user[1],
                'email': user[2],
                'phone': user[3],
                'student_id': user[4],
                'role': user[6],
                'department': user[7]
            }
        return False, None
    
    def get_all_courses(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM courses ORDER BY course_name')
        courses = cursor.fetchall()
        conn.close()
        return courses
    
    def get_modules_by_course(self, course_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM modules WHERE course_id = ?', (course_id,))
        modules = cursor.fetchall()
        conn.close()
        return modules
    
    def enroll_student(self, user_id, module_id):
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            confirmation_code = ''.join(random.choices(string.digits, k=6))
            
            cursor.execute('''
                INSERT INTO enrollments (user_id, module_id, confirmation_code)
                VALUES (?, ?, ?)
            ''', (user_id, module_id, confirmation_code))
            
            conn.commit()
            conn.close()
            return True, confirmation_code
        except sqlite3.IntegrityError:
            return False, "Already enrolled in this module!"
    
    def get_user_enrollments(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT e.*, m.module_name, m.module_code, c.course_name
            FROM enrollments e
            JOIN modules m ON e.module_id = m.id
            JOIN courses c ON m.course_id = c.id
            WHERE e.user_id = ? AND e.status = 'active'
        ''', (user_id,))
        enrollments = cursor.fetchall()
        conn.close()
        return enrollments
    
    def get_available_exams(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT DISTINCT e.*, m.module_name, m.module_code, c.course_name
            FROM exams e
            JOIN modules m ON e.module_id = m.id
            JOIN courses c ON m.course_id = c.id
            JOIN enrollments en ON en.module_id = m.id
            WHERE en.user_id = ? AND en.status = 'active'
            AND e.exam_date >= date('now')
        ''', (user_id,))
        exams = cursor.fetchall()
        conn.close()
        return exams
    
    def register_for_exam(self, user_id, exam_id):
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO exam_registrations (user_id, exam_id)
                VALUES (?, ?)
            ''', (user_id, exam_id))
            conn.commit()
            conn.close()
            return True, "Successfully registered for exam!"
        except sqlite3.IntegrityError:
            return False, "Already registered for this exam!"
    
    def get_registered_exams(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT e.*, m.module_name, m.module_code, c.course_name, er.registration_date, er.status
            FROM exam_registrations er
            JOIN exams e ON er.exam_id = e.id
            JOIN modules m ON e.module_id = m.id
            JOIN courses c ON m.course_id = c.id
            WHERE er.user_id = ?
            ORDER BY e.exam_date
        ''', (user_id,))
        exams = cursor.fetchall()
        conn.close()
        return exams
    
    def send_message(self, sender_id, receiver_id, subject, message, parent_id=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO messages (sender_id, receiver_id, subject, message, parent_message_id)
            VALUES (?, ?, ?, ?, ?)
        ''', (sender_id, receiver_id, subject, message, parent_id))
        conn.commit()
        conn.close()
        return True
    
    def get_messages(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT m.*, 
                   sender.full_name as sender_name,
                   sender.role as sender_role,
                   receiver.full_name as receiver_name,
                   receiver.role as receiver_role
            FROM messages m
            JOIN users sender ON m.sender_id = sender.id
            JOIN users receiver ON m.receiver_id = receiver.id
            WHERE m.receiver_id = ? OR m.sender_id = ?
            ORDER BY m.sent_at DESC
        ''', (user_id, user_id))
        messages = cursor.fetchall()
        conn.close()
        return messages
    
    def get_all_messages_admin(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT m.*, 
                   sender.full_name as sender_name,
                   sender.role as sender_role,
                   receiver.full_name as receiver_name,
                   receiver.role as receiver_role
            FROM messages m
            JOIN users sender ON m.sender_id = sender.id
            JOIN users receiver ON m.receiver_id = receiver.id
            ORDER BY m.sent_at DESC
        ''')
        messages = cursor.fetchall()
        conn.close()
        return messages
    
    def mark_message_read(self, message_id, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE messages 
            SET read_status = 1, read_at = CURRENT_TIMESTAMP
            WHERE id = ? AND receiver_id = ?
        ''', (message_id, user_id))
        conn.commit()
        conn.close()
    
    def get_unread_count(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT COUNT(*) FROM messages
            WHERE receiver_id = ? AND read_status = 0
        ''', (user_id,))
        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    def create_support_ticket(self, user_id, subject, message):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO support_tickets (user_id, subject, message)
            VALUES (?, ?, ?)
        ''', (user_id, subject, message))
        ticket_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return ticket_id
    
    def add_ticket_response(self, ticket_id, responder_id, response):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO ticket_responses (ticket_id, responder_id, response)
            VALUES (?, ?, ?)
        ''', (ticket_id, responder_id, response))
        cursor.execute('''
            UPDATE support_tickets
            SET updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (ticket_id,))
        conn.commit()
        conn.close()
    
    def get_support_tickets(self, user_id=None, role=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if role in ['Admin', 'Faculty']:
            cursor.execute('''
                SELECT st.*, u.full_name, u.email, u.role as user_role
                FROM support_tickets st
                JOIN users u ON st.user_id = u.id
                ORDER BY st.updated_at DESC
            ''')
        else:
            cursor.execute('''
                SELECT st.*, u.full_name, u.email, u.role as user_role
                FROM support_tickets st
                JOIN users u ON st.user_id = u.id
                WHERE st.user_id = ?
                ORDER BY st.updated_at DESC
            ''', (user_id,))
        
        tickets = cursor.fetchall()
        conn.close()
        return tickets
    
    def get_ticket_responses(self, ticket_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT tr.*, u.full_name, u.role
            FROM ticket_responses tr
            JOIN users u ON tr.responder_id = u.id
            WHERE tr.ticket_id = ?
            ORDER BY tr.created_at
        ''', (ticket_id,))
        responses = cursor.fetchall()
        conn.close()
        return responses
    
    def add_course(self, course_code, course_name, department, credits, description, created_by):
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO courses (course_code, course_name, department, credits, description, created_by)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (course_code, course_name, department, credits, description, created_by))
            conn.commit()
            conn.close()
            return True, "Course added successfully!"
        except sqlite3.IntegrityError:
            return False, "Course code already exists!"
    
    def add_module(self, module_code, module_name, course_id, description):
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO modules (module_code, module_name, course_id, description)
                VALUES (?, ?, ?, ?)
            ''', (module_code, module_name, course_id, description))
            conn.commit()
            conn.close()
            return True, "Module added successfully!"
        except sqlite3.IntegrityError:
            return False, "Module code already exists!"
    
    def create_exam(self, exam_name, module_id, exam_date, exam_time, duration, venue, created_by):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO exams (exam_name, module_id, exam_date, exam_time, duration, venue, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (exam_name, module_id, exam_date, exam_time, duration, venue, created_by))
        conn.commit()
        conn.close()
        return True, "Exam created successfully!"
    
    def get_all_modules(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT m.*, c.course_name, c.course_code
            FROM modules m
            JOIN courses c ON m.course_id = c.id
            ORDER BY c.course_name, m.module_name
        ''')
        modules = cursor.fetchall()
        conn.close()
        return modules
    
    def search_items(self, query, user_role='Student'):
        conn = self.get_connection()
        cursor = conn.cursor()
        results = {'courses': [], 'modules': [], 'exams': []}
        
        search_query = f'%{query}%'
        
        cursor.execute('''
            SELECT * FROM courses
            WHERE course_name LIKE ? OR course_code LIKE ? OR department LIKE ?
        ''', (search_query, search_query, search_query))
        results['courses'] = cursor.fetchall()
        
        cursor.execute('''
            SELECT m.*, c.course_name
            FROM modules m
            JOIN courses c ON m.course_id = c.id
            WHERE m.module_name LIKE ? OR m.module_code LIKE ?
        ''', (search_query, search_query))
        results['modules'] = cursor.fetchall()
        
        cursor.execute('''
            SELECT e.*, m.module_name, c.course_name
            FROM exams e
            JOIN modules m ON e.module_id = m.id
            JOIN courses c ON m.course_id = c.id
            WHERE e.exam_name LIKE ? OR m.module_name LIKE ?
        ''', (search_query, search_query))
        results['exams'] = cursor.fetchall()
        
        conn.close()
        return results
    
    def get_all_users(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id, full_name, email, role, department, created_at FROM users ORDER BY created_at DESC')
        users = cursor.fetchall()
        conn.close()
        return users
    
    def get_users_by_role(self, role):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id, full_name, email FROM users WHERE role = ?', (role,))
        users = cursor.fetchall()
        conn.close()
        return users
