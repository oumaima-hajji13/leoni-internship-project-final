# LEONI Internship Platform - Backend Integration Plan

## Overview
This plan outlines the step-by-step integration of a Flask backend with the existing frontend templates. The backend will be simple and educational-focused, not production-ready.

## Required Backend Routes (Based on Frontend Analysis)

### Main Application Routes
- `GET /` → `index()` → `welcom.html` (Welcome page)
- `GET /login` → `login()` → `login.html` (Login form)
- `POST /login` → `login()` → Handle login authentication
- `GET /signup_selection` → `signup_selection()` → `signup_selection.html`
- `POST /sign_selection` → `sign_selection()` → Handle signup type selection
- `GET /contact` → `contact()` → `contact.html`
- `GET /offers` → `offers()` → `offers.html` (with optional category filter)
- `GET /dep` → `dep()` → `dep.html` (Departments)

### Student-Specific Routes
- `GET /student` → `student()` → `student.html` (Student dashboard)
- `GET /apply/<offer_id>` → `apply()` → `application_form.html`
- `POST /apply/<offer_id>` → `apply()` → Handle application submission
- `GET /application_status` → `application_status()` → `application_status.html`

### HR/Admin Routes
- `GET /rh` → `rh()` → `RH.html` (HR dashboard)
- `GET /applications` → `applications()` → `applications.html`
- `POST /manage_application` → `manage_application()` → Handle application management
- `POST /update_application_status/<application_id>` → Update application status

### Monitor Route
- `GET /monitor` → `monitor()` → `monitor.html`

## Phase 1: Basic Flask Setup
- [ ] Create `app.py` with Flask app initialization
- [ ] Set up basic routing structure
- [ ] Configure template directory to `frontend/templates`
- [ ] Configure static files directory to `frontend/static`
- [ ] Create `requirements.txt` with Flask dependencies
- [ ] Test basic route rendering

## Phase 2: User Authentication System
- [ ] Create simple user model (in-memory for educational purposes)
- [ ] Implement login/logout functionality
- [ ] Add session management
- [ ] Create user roles (Student, HR, Admin)
- [ ] Implement signup flow for different user types

## Phase 3: Data Models & Storage
- [ ] Design simple data structures for:
  - Users (students, HR staff)
  - Internship offers
  - Applications
  - Departments
- [ ] Implement in-memory data storage (lists/dictionaries)
- [ ] Add sample data for testing

## Phase 4: Core Functionality
- [ ] Implement internship offers display with category filtering
- [ ] Create application submission system
- [ ] Build application status tracking
- [ ] Add basic application management for HR

## Phase 5: Advanced Features
- [ ] Dashboard functionality for students
- [ ] HR management interface
- [ ] Application status updates
- [ ] Basic search and filtering

## Phase 6: Polish & Testing
- [ ] Add flash messages for user feedback
- [ ] Implement proper error handling
- [ ] Test all routes and functionality
- [ ] Add basic form validation

## Technical Specifications

### Dependencies
- Flask (web framework)
- Flask-Session (session management)
- Werkzeug (password hashing)

### Data Structure Examples

#### User Model
```python
{
    'id': 1,
    'username': 'john_doe',
    'password': 'hashed_password',
    'email': 'john@example.com',
    'role': 'student',  # 'student', 'hr', 'admin'
    'full_name': 'John Doe',
    'created_at': datetime
}
```

#### Internship Offer Model
```python
{
    'id': 1,
    'title': 'Software Engineering Internship',
    'department': 'IT & Digitalization',
    'category': 'it',
    'description': 'Work on enterprise systems...',
    'requirements': ['Python', 'Flask'],
    'location': 'Sousse, Tunisia',
    'duration': '3 months',
    'status': 'open'
}
```

#### Application Model
```python
{
    'id': 1,
    'user_id': 1,
    'offer_id': 1,
    'status': 'pending',  # 'pending', 'accepted', 'rejected'
    'submitted_at': datetime,
    'cover_letter': 'text',
    'resume_path': 'path/to/resume.pdf'
}
```

## File Structure After Integration
```
leoni-project/
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── data/                   # Data modules
│   ├── __init__.py
│   ├── users.py           # User data and functions
│   ├── offers.py          # Internship offers data
│   └── applications.py    # Applications data
├── utils/                  # Utility functions
│   ├── __init__.py
│   ├── auth.py            # Authentication helpers
│   └── helpers.py         # General helper functions
├── frontend/
│   ├── templates/         # Existing templates
│   └── static/           # Existing static files
├── CLAUDE.md
└── plan.md
```

## Testing Strategy
After each phase:
1. Start Flask development server
2. Test routes in browser
3. Verify template rendering
4. Check form submissions
5. Validate user flows

## Notes
- Keep it simple and educational
- Use in-memory storage (no database)
- Focus on functionality over security
- Add comments for learning purposes
- Test thoroughly after each phase