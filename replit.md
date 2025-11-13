# Fuma Education Platform

## Overview
A modern, full-featured educational platform built with Streamlit for managing courses, modules, exams, and student-faculty-admin interactions. The platform features role-based access control, messaging system with read receipts, support ticketing, and an Instagram-inspired modern UI.

## Project Status
**Version:** 1.0.0  
**Last Updated:** November 13, 2025  
**Status:** Production Ready

## Recent Changes
- **November 13, 2025**: Complete platform rebuild
  - Implemented role-based authentication (Student, Faculty, Admin)
  - Created messaging system with blue tick read receipts
  - Built support ticket system with chatbot
  - Added module registration with confirmation codes
  - Fixed exam registration logic
  - Implemented Basotho phone number validation
  - Added working search functionality
  - Created Instagram-inspired modern UI with light color palette
  - Fixed critical login authentication bug (password hash column index)

## Architecture

### Technology Stack
- **Framework**: Streamlit (Python web framework)
- **Database**: SQLite3 (embedded database)
- **Authentication**: bcrypt (password hashing)
- **UI Components**: streamlit-option-menu
- **Data Processing**: pandas

### Database Schema
1. **users**: Stores all user accounts (students, faculty, admin)
2. **courses**: Course catalog with departments and credits
3. **modules**: Individual modules within courses
4. **enrollments**: Student module registrations with confirmation codes
5. **exams**: Exam schedule and details
6. **exam_registrations**: Student exam registrations
7. **messages**: Direct messaging between users with read receipts
8. **support_tickets**: Customer support tickets
9. **ticket_responses**: Support ticket response threads

### Role-Based Features

#### Student Features
- Dashboard with enrolled modules and upcoming exams
- Search courses, modules, and exams
- Module enrollment with confirmation codes
- Exam registration from enrolled modules
- View registered exams with details
- Messaging with faculty and admin
- Support ticket system with AI chatbot
- Blue tick read receipts on messages

#### Faculty Features
- Create and manage exams
- View all student enrollments
- Respond to support tickets
- Message students and admin
- View exam schedules
- Monitor student progress

#### Admin Features
- Full system access and oversight
- Add/edit/delete courses and modules
- Manage all users
- View all messages (including student-faculty)
- Respond to all support tickets
- System analytics dashboard
- User management interface

### Key Features

#### Messaging System
- Direct messages between any users based on role
- Blue tick (✓✓) when message is read, single tick (✓) when sent
- Unread message counter in sidebar
- Subject and message body support
- Threaded conversations
- Role-based access (students can message faculty/admin, faculty can message all)

#### Module Registration
- Proper enrollment tracking without duplicates
- 6-digit confirmation codes for each enrollment
- Status tracking (active/inactive)
- Course-module hierarchy
- Module search functionality
- Fixed: modules now persist in registered list

#### Exam Registration
- Only shows exams for enrolled modules
- Prevents duplicate registrations
- Date and time scheduling
- Venue management
- Registration status tracking
- Fixed: proper exam filtering and display

#### Support System
- Ticket-based support system
- AI chatbot with FAQ responses
- Faculty/Admin can view and respond to all tickets
- Students can view their own tickets
- Response threading
- Status tracking (open/closed)
- Escalation to human support

#### Search Functionality
- Real-time search across courses, modules, and exams
- Keyword matching on names, codes, and descriptions
- Role-based result filtering
- Fixed: now working correctly with proper database queries

### UI/UX Design

#### Design Philosophy
- Instagram-inspired modern aesthetic
- Light color palette with gradient accents
- Smooth transitions and hover effects
- Card-based layouts
- Responsive design
- Clean typography (Inter font family)

#### Color Scheme
- Primary gradient: #667eea → #764ba2 (purple)
- Background gradient: #f5f7fa → #c3cfe2 (light blue)
- Success: #10b981 (green)
- Warning: #f59e0b (orange)
- Error: #ef4444 (red)
- Info: #3b82f6 (blue)

#### Components
- Gradient sidebar navigation
- Card containers with shadow and hover effects
- Badge indicators for roles and status
- Notification counters
- Confirmation code displays
- Stat boxes for dashboard metrics
- Read receipt indicators (blue ticks)

### Basotho Localization
- Phone number format: +266 XXXX XXXX
- Phone validation and formatting
- Lesotho timezone support
- Local date formats (DD MMM YYYY)

## User Accounts

### Default Admin Account
- **Email**: admin@fuma.edu
- **Password**: admin123
- **Phone**: +266 5000 0000
- **ID**: ADM001

### Default Faculty Accounts
- **Faculty 1**: 
  - Email: faculty1@fuma.edu
  - Password: faculty123
  - Name: Dr. Mpho Lesotho
  - Department: Computing & IT
  
- **Faculty 2**: 
  - Email: faculty2@fuma.edu
  - Password: faculty123
  - Name: Prof. Thabo Molapo
  - Department: Business & Management
  
- **Faculty 3**: 
  - Email: faculty3@fuma.edu
  - Password: faculty123
  - Name: Dr. Lineo Moshoeshoe
  - Department: Engineering

### Student Registration
Only students can register through the Student Registration tab with:
- Full name
- Email (validated)
- Phone number (Basotho format: +266 XXXX XXXX)
- Student ID (6-12 alphanumeric)
- Department (dropdown menu with options):
  - Computing & IT
  - Business & Management
  - Engineering
  - Arts & Humanities
  - Education
  - Health Sciences
  - Agriculture
  - Law
- Password (minimum 6 characters)

**Note**: Faculty and Admin accounts are pre-configured and cannot be created through registration.

## File Structure
```
.
├── app.py                 # Main Streamlit application
├── database.py            # Database operations and models
├── utils.py              # Helper functions and validators
├── styles.py             # CSS styling
├── fuma_education.db     # SQLite database (auto-generated)
├── replit.md            # Project documentation
├── pyproject.toml       # Python dependencies
└── .streamlit/
    └── config.toml      # Streamlit configuration
```

## Running the Application

The app runs automatically via the configured workflow:
```bash
streamlit run app.py --server.port 5000
```

Access the application at: http://0.0.0.0:5000

## Development Notes

### Known Issues Resolved
- ✅ Login authentication (password hash column fix)
- ✅ Module registration persistence
- ✅ Exam registration filtering
- ✅ Search functionality
- ✅ Message read receipts
- ✅ Support ticket visibility

### Future Enhancements
- File attachments for messages and exam submissions
- Real-time notifications via WebSockets
- Email notifications for new messages
- Advanced search filters (by date, status)
- Export functionality for reports
- Grade management system
- Calendar integration
- Mobile app version

### Security Considerations
- Passwords hashed with bcrypt
- SQL injection prevention via parameterized queries
- Role-based access control enforced
- Session state management
- Input validation for all forms

## API & Integration Notes

### OpenAI Integration (Optional)
The platform is ready for OpenAI integration for advanced AI support.
To enable:
1. Add OPENAI_API_KEY to environment secrets
2. Uncomment AI features in utils.py
3. Implement advanced chatbot responses

Current implementation uses rule-based chatbot with common FAQ responses.

## Maintenance

### Database Backup
The SQLite database file (`fuma_education.db`) should be backed up regularly.

### Adding Default Data
Default data is created on first run:
- Admin user account
- Sample courses and modules
- Department structure

### Monitoring
Check workflow logs for errors:
- Application startup issues
- Database connection problems
- Authentication failures

## Support & Contact
For technical support or issues:
- Email: admin@fuma.edu
- Phone: +266 5000 0000
- Use the in-app support ticket system
