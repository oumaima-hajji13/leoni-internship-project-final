from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import json
import os

# Import database models
from database import (
    db, init_db, User, Offer, Application, Task, Notification, Session,
    create_notification, notify_task_assignment, notify_task_completion, 
    notify_application_update, notify_hr_announcement, notify_task_ready_for_review,
    notify_task_approved, notify_task_revision_requested, get_user_notifications,
    get_unread_notification_count
)

# Initialize Flask app
app = Flask(__name__, 
           template_folder='frontend/templates',
           static_folder='frontend/static')

# Configure app
app.config['SECRET_KEY'] = 'educational-secret-key-not-for-production'
app.config['SESSION_TYPE'] = 'filesystem'

# Database configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(basedir, "leoni_internships.db")}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
init_db(app)

# Helper functions
def get_current_user():
    """Get current logged in user from database"""
    if 'user_id' in session:
        return User.query.get(session['user_id'])
    return None

def is_logged_in():
    """Check if user is logged in"""
    return 'user_id' in session and get_current_user() is not None

def get_user_notifications(user_id, limit=10):
    """Get recent notifications for a user"""
    return Notification.query.filter_by(recipient_id=user_id).order_by(Notification.created_at.desc()).limit(limit).all()

def get_unread_notification_count(user_id):
    """Get count of unread notifications for a user"""
    return Notification.query.filter_by(recipient_id=user_id, is_read=False).count()

# Routes
@app.route('/')
def index():
    """Main welcome page"""
    return render_template('welcom.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page and authentication"""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            session['user_id'] = user.id
            session['username'] = user.username
            session['role'] = user.role
            flash('Login successful!', 'success')
            
            # Redirect based on role
            if user.role == 'student':
                return redirect(url_for('student'))
            elif user.role == 'hr':
                return redirect(url_for('rh'))
            elif user.role == 'monitor':
                return redirect(url_for('monitor'))
            else:
                return redirect(url_for('index'))
        else:
            flash('Invalid username or password!', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/signup_selection')
def signup_selection():
    """Signup selection page"""
    return render_template('signup_selection.html')

@app.route('/sign_selection', methods=['POST'])
def sign_selection():
    """Handle signup selection"""
    selection = request.form.get('role')
    
    if selection == 'student':
        return redirect(url_for('signup_student'))
    elif selection == 'rh':
        return redirect(url_for('signup_hr'))
    elif selection == 'monitor':
        return redirect(url_for('signup_monitor'))
    else:
        flash('Please select a registration type.', 'warning')
        return redirect(url_for('signup_selection'))

@app.route('/signup_student', methods=['GET', 'POST'])
def signup_student():
    """Student registration"""
    if request.method == 'POST':
        # Get form data
        full_name = request.form['full_name']
        email = request.form['email']
        username = request.form['username']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        university = request.form.get('university', '')
        field_of_study = request.form['field_of_study']
        
        # Validation
        if password != confirm_password:
            flash('Passwords do not match!', 'danger')
            return render_template('signup_form_student.html')
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists!', 'danger')
            return render_template('signup_form_student.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered!', 'danger')
            return render_template('signup_form_student.html')
        
        # Create new user
        new_user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            full_name=full_name,
            role='student',
            university=university,
            field_of_study=field_of_study
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        flash('Account created successfully! You can now login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('signup_form_student.html')

@app.route('/signup_hr', methods=['GET', 'POST'])
def signup_hr():
    """HR staff registration"""
    if request.method == 'POST':
        # Get form data
        full_name = request.form['full_name']
        email = request.form['email']
        username = request.form['username']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        department = request.form['department']
        employee_id = request.form['employee_id']
        
        # Validation
        if password != confirm_password:
            flash('Passwords do not match!', 'danger')
            return render_template('signup_form_hr.html')
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists!', 'danger')
            return render_template('signup_form_hr.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered!', 'danger')
            return render_template('signup_form_hr.html')
        
        # Validate LEONI email
        if not email.endswith('@leoni.com'):
            flash('Please use a valid LEONI email address.', 'danger')
            return render_template('signup_form_hr.html')
        
        # Create new HR user
        new_user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            full_name=full_name,
            role='hr',
            department=department,
            employee_id=employee_id
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        flash('HR account created successfully! You can now login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('signup_form_hr.html')

@app.route('/signup_monitor', methods=['GET', 'POST'])
def signup_monitor():
    """Monitor registration"""
    if request.method == 'POST':
        # Get form data
        full_name = request.form['full_name']
        email = request.form['email']
        username = request.form['username']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        company = request.form.get('company', '')
        position = request.form['position']
        specialization = request.form['specialization']
        experience_years = request.form['experience_years']
        
        # Validation
        if password != confirm_password:
            flash('Passwords do not match!', 'danger')
            return render_template('signup_form_monitor.html')
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists!', 'danger')
            return render_template('signup_form_monitor.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered!', 'danger')
            return render_template('signup_form_monitor.html')
        
        # Create new monitor user
        new_user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            full_name=full_name,
            role='monitor',
            company=company,
            position=position,
            specialization=specialization,
            experience_years=experience_years
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        flash('Monitor account created successfully! You can now login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('signup_form_monitor.html')

@app.route('/contact')
def contact():
    """Contact page"""
    return render_template('contact.html')
all_offers = [
    {
        'id': 1,
        'title': 'Software Development Internship',
        'category': 'IT',
        'description': 'Work on web and mobile applications, contributing to real projects and learning new technologies.',
        'requirements_list': ['Python', 'SQL', 'Problem-solving'],
        
    },
    {
        'id': 2,
        'title': 'Mechanical Engineering Internship',
        'category': 'Engineering',
        'description': 'Assist in the design and testing of new mechanical components for our automotive systems.',
        'requirements_list': ['CAD software', 'Fluid dynamics', 'Prototyping'],
        
    },
    {
        'id': 3,
        'title': 'Data Analyst Internship',
        'category': 'IT',
        'description': 'Analyze large datasets to provide business insights, support decision-making, and improve operational efficiency.',
        'requirements_list': ['SQL', 'Data Visualization Tools (Tableau, Power BI)', 'Statistical Analysis'],
        
    },
    {
        'id': 4,
        'title': 'Electrical Engineering Internship',
        'category': 'Engineering',
        'description': 'Contribute to the development and testing of electrical wiring harnesses for the automotive sector.',
        'requirements_list': ['Circuit design', 'PCB layout', 'Matlab/Simulink'],
        
    },
    {
        'id': 5,
        'title': 'Supply Chain Management Internship',
        'category': 'Business & Management',
        'description': 'Optimize logistics and inventory processes to enhance efficiency and reduce costs across the supply chain.',
        'requirements_list': ['Logistics', 'Inventory Management', 'Analytical skills'],
        
    },
    {
        'id': 6,
        'title': 'Human Resources Internship',
        'category': 'Business & Management',
        'description': 'Support the HR team with recruitment, employee relations, and administrative tasks.',
        'requirements_list': ['Interpersonal skills', 'Organizational abilities', 'MS Office'],
        
    },
    {
        'id': 7,
        'title': 'Industrial Engineering Internship',
        'category': 'Engineering',
        'description': 'Analyze and improve manufacturing processes to increase productivity and ensure quality control on the factory floor.',
        'requirements_list': ['Lean Manufacturing', 'Process Optimization', 'Project Management'],
        
    },
    {
        'id': 8,
        'title': 'Finance & Accounting Internship',
        'category': 'Finance',
        'description': 'Assist with financial reporting, budgeting, and variance analysis to support the finance department.',
        'requirements_list': ['Financial analysis', 'Excel proficiency', 'Accounting principles'],
        
    },
    {
        'id': 9,
        'title': 'Marketing & Communications Internship',
        'category': 'Business & Management',
        'description': 'Help develop and implement digital marketing campaigns and manage social media channels to promote LEONI.',
        'requirements_list': ['Social media marketing', 'Content creation', 'Communication skills'],
        
    }
]


@app.route('/offers')
def offers():
    """Offers page with optional category filtering"""
    category = request.args.get('category')
    
    if category:
        filtered_offers = Offer.query.filter_by(category=category, status='open').all()
    else:
        filtered_offers = Offer.query.filter_by(status='open').all()
    
    # Add requirements as list to each offer for template
    for offer in filtered_offers:
        offer.requirements_list = offer.get_requirements_list()
    
    return render_template('offers.html', offers=filtered_offers, category=category)



@app.route('/student')
def student():
    """Student dashboard"""
    if not is_logged_in() or session.get('role') != 'student':
        flash('Please login as a student to access this page.', 'warning')
        return redirect(url_for('login'))
    
    user = get_current_user()
    
    # Get user's applications
    user_applications = Application.query.filter_by(user_id=user.id).all()
    
    # Calculate application statistics
    total_applications = len(user_applications)
    pending_applications = len([app for app in user_applications if app.status == 'pending'])
    accepted_applications = len([app for app in user_applications if app.status == 'accepted'])
    rejected_applications = len([app for app in user_applications if app.status == 'rejected'])
    
    # Get available offers (not applied to yet)
    applied_offer_ids = [app.offer_id for app in user_applications]
    available_offers = Offer.query.filter(~Offer.id.in_(applied_offer_ids), Offer.status == 'open').all()
    
    # Recent activity (last 5 applications)
    recent_applications = Application.query.filter_by(user_id=user.id).order_by(Application.submitted_at.desc()).limit(5).all()
    
    # Get user's tasks
    user_tasks = Task.query.filter_by(assigned_to=user.id).order_by(Task.created_at.desc()).all()
    
    # Calculate task statistics
    total_tasks = len(user_tasks)
    pending_tasks = len([task for task in user_tasks if task.status == 'assigned'])
    in_progress_tasks = len([task for task in user_tasks if task.status == 'in_progress'])
    completed_tasks = len([task for task in user_tasks if task.status == 'completed'])
    overdue_tasks = len([task for task in user_tasks if task.status == 'overdue'])
    
    # Get notifications
    notifications = get_user_notifications(user.id, limit=10)
    unread_count = get_unread_notification_count(user.id)
    
    return render_template('student.html', 
                         user=user, 
                         applications=user_applications,
                         total_applications=total_applications,
                         pending_applications=pending_applications,
                         accepted_applications=accepted_applications,
                         rejected_applications=rejected_applications,
                         available_offers=available_offers,
                         recent_applications=recent_applications,
                         tasks=user_tasks,
                         total_tasks=total_tasks,
                         pending_tasks=pending_tasks,
                         in_progress_tasks=in_progress_tasks,
                         completed_tasks=completed_tasks,
                         overdue_tasks=overdue_tasks,
                         notifications=notifications,
                         unread_count=unread_count)

@app.route('/rh')
def rh():
    """HR dashboard"""
    if not is_logged_in() or session.get('role') != 'hr':
        flash('Please login as HR staff to access this page.', 'warning')
        return redirect(url_for('login'))
    
    user = get_current_user()
    
    # Get all applications
    all_applications = Application.query.all()
    
    # Calculate application statistics
    total_applications = len(all_applications)
    pending_applications = len([app for app in all_applications if app.status == 'pending'])
    accepted_applications = len([app for app in all_applications if app.status == 'accepted'])
    rejected_applications = len([app for app in all_applications if app.status == 'rejected'])
    
    # Calculate offer statistics
    all_offers = Offer.query.all()
    total_offers = len(all_offers)
    applications_per_offer = {}
    for offer in all_offers:
        applications_per_offer[offer.id] = Application.query.filter_by(offer_id=offer.id).count()
    
    # Get recent applications (last 10)
    recent_applications = Application.query.order_by(Application.submitted_at.desc()).limit(10).all()
    
    # Statistics by department
    dept_stats = {}
    for offer in all_offers:
        dept = offer.department
        if dept not in dept_stats:
            dept_stats[dept] = {'offers': 0, 'applications': 0}
        dept_stats[dept]['offers'] += 1
        dept_stats[dept]['applications'] += applications_per_offer[offer.id]
    
    return render_template('RH.html', 
                         user=user,
                         applications=all_applications, 
                         offers=all_offers,
                         total_applications=total_applications,
                         pending_applications=pending_applications,
                         accepted_applications=accepted_applications,
                         rejected_applications=rejected_applications,
                         total_offers=total_offers,
                         applications_per_offer=applications_per_offer,
                         recent_applications=recent_applications,
                         dept_stats=dept_stats)

@app.route('/applications')
def applications():
    """Applications management page"""
    if not is_logged_in() or session.get('role') != 'hr':
        flash('Access denied.', 'danger')
        return redirect(url_for('login'))
    
    all_applications = Application.query.all()
    return render_template('applications.html', applications=all_applications)

@app.route('/application_form/<int:offer_id>', methods=['GET', 'POST'])
def application_form(offer_id):
    """Application form and submission for both logged-in and anonymous users"""
    offer = Offer.query.get_or_404(offer_id)

    if request.method == 'POST':
        # Get form data
        full_name = request.form['name']
        email = request.form['email']
        phone = request.form.get('telephone')
        start_date_str = request.form.get('internshipDate')
        faculty = request.form.get('faculty')
        cv_file = request.files.get('cvUpload')
        cover_letter = ""

        # Handle CV upload - basic implementation
        cv_filename = None
        if cv_file:
            from werkzeug.utils import secure_filename
            cv_filename = secure_filename(cv_file.filename)
            # In a real app, you would save the file to a configured upload folder
            # For example: cv_file.save(os.path.join(app.config['UPLOAD_FOLDER'], cv_filename))
            # Make sure to configure UPLOAD_FOLDER in your app config.

        # Parse date
        start_date = None
        if start_date_str:
            try:
                start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid date format for start date. Please use YYYY-MM-DD.', 'danger')
                return render_template('application_form.html', offer=offer)

        # Create new application
        new_application = Application(
            offer_id=offer_id,
            applicant_name=full_name,
            applicant_email=email,
            applicant_phone=phone,
            internship_start_date=start_date,
            applicant_faculty=faculty,
            cv_path=cv_filename,
            cover_letter=cover_letter,
            status='pending'
        )

        # If user is logged in as a student, associate the application with them
        if is_logged_in() and session.get('role') == 'student':
            user = get_current_user()
            new_application.user_id = user.id
            
            # Prevent logged-in students from applying multiple times
            existing_application = Application.query.filter_by(user_id=user.id, offer_id=offer_id).first()
            if existing_application:
                flash('You have already applied for this offer.', 'warning')
                return redirect(url_for('offers'))

        db.session.add(new_application)
        db.session.commit()
        
        flash('Application submitted successfully!', 'success')
        # Redirecting to a generic status page. A more robust solution would
        # involve a way for anonymous users to check their status, e.g., via a tokenized link.
        return redirect(url_for('application_status'))

    # GET request
    offer.requirements_list = offer.get_requirements_list()
    return render_template('application_form.html', offer=offer)

@app.route('/application_status')
def application_status():
    """Application status page"""
    if not is_logged_in():
        flash('Please login to view application status.', 'warning')
        return redirect(url_for('login'))
    
    user = get_current_user()
    
    if user.role == 'student':
        # Get user's applications with full details
        user_applications = Application.query.filter_by(user_id=user.id).all()
        
        return render_template('application_status.html', 
                             user=user, 
                             applications=user_applications)
    else:
        return render_template('application_status.html', user=user)

@app.route('/monitor')
def monitor():
    """Monitor dashboard"""
    if not is_logged_in() or session.get('role') != 'monitor':
        flash('Please login as a monitor to access this page.', 'warning')
        return redirect(url_for('login'))
    
    user = get_current_user()
    
    # Get all applications for monitoring
    all_applications = Application.query.all()
    
    # Get tasks assigned by this monitor
    assigned_tasks = Task.query.filter_by(assigned_by=user.id).order_by(Task.created_at.desc()).all()
    
    # Calculate task statistics
    total_tasks = len(assigned_tasks)
    pending_tasks = len([task for task in assigned_tasks if task.status == 'assigned'])
    in_progress_tasks = len([task for task in assigned_tasks if task.status == 'in_progress'])
    ready_for_review_tasks = len([task for task in assigned_tasks if task.status == 'ready_for_review'])
    completed_tasks = len([task for task in assigned_tasks if task.status == 'completed'])
    
    # Get students for quick reference
    students = User.query.filter_by(role='student').all()
    
    # Get recent notifications for monitor
    notifications = get_user_notifications(user.id, limit=5)
    unread_count = get_unread_notification_count(user.id)
    
    return render_template('monitor.html', 
                         user=user, 
                         applications=all_applications,
                         tasks=assigned_tasks,
                         total_tasks=total_tasks,
                         pending_tasks=pending_tasks,
                         in_progress_tasks=in_progress_tasks,
                         ready_for_review_tasks=ready_for_review_tasks,
                         completed_tasks=completed_tasks,
                         students=students,
                         notifications=notifications,
                         unread_count=unread_count)

@app.route('/manage_application', methods=['POST'])
def manage_application():
    """Handle application management actions from HR"""
    if not is_logged_in() or session.get('role') != 'hr':
        flash('Access denied.', 'danger')
        return redirect(url_for('login'))
    
    action = request.form.get('action')
    app_id = int(request.form.get('application_id'))
    
    application = Application.query.get_or_404(app_id)
    old_status = application.status
    
    if action == 'accept':
        application.status = 'accepted'
        flash('Application accepted.', 'success')
    elif action == 'reject':
        application.status = 'rejected'
        flash('Application rejected.', 'info')
    
    application.updated_at = datetime.utcnow()
    
    # Create notification for status change
    if old_status != application.status:
        notify_application_update(application, old_status, application.status)
    
    db.session.commit()
    
    return redirect(url_for('rh'))

@app.route('/update_application_status/<int:application_id>', methods=['POST'])
def update_application_status(application_id):
    """Update application status"""
    if not is_logged_in() or session.get('role') != 'hr':
        flash('Access denied.', 'danger')
        return redirect(url_for('login'))
    
    new_status = request.form.get('status')
    application = Application.query.get_or_404(application_id)
    old_status = application.status
    
    application.status = new_status
    application.updated_at = datetime.utcnow()
    
    # Create notification for status change
    if old_status != new_status:
        notify_application_update(application, old_status, new_status)
    
    db.session.commit()
    
    flash(f'Application status updated to {new_status}.', 'success')
    return redirect(url_for('applications'))

# Task Management Routes
@app.route('/tasks')
def tasks():
    """Tasks page - different view based on role"""
    if not is_logged_in():
        flash('Please login to view tasks.', 'warning')
        return redirect(url_for('login'))
    
    user = get_current_user()
    
    if user.role == 'student':
        # Student sees their assigned tasks
        user_tasks = Task.query.filter_by(assigned_to=user.id).order_by(Task.created_at.desc()).all()
        return render_template('tasks_student.html', user=user, tasks=user_tasks)
    
    elif user.role == 'monitor':
        # Monitor sees tasks they've assigned
        assigned_tasks = Task.query.filter_by(assigned_by=user.id).order_by(Task.created_at.desc()).all()
        # Get students for task assignment
        students = User.query.filter_by(role='student').all()
        return render_template('tasks_monitor.html', user=user, tasks=assigned_tasks, students=students)
    
    else:
        # HR sees all tasks
        all_tasks = Task.query.order_by(Task.created_at.desc()).all()
        return render_template('tasks_hr.html', user=user, tasks=all_tasks)

@app.route('/create_task', methods=['GET', 'POST'])
def create_task():
    """Create a new task (Monitor only)"""
    if not is_logged_in() or session.get('role') != 'monitor':
        flash('Access denied. Only monitors can create tasks.', 'danger')
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        user = get_current_user()
        
        # Get form data
        title = request.form['title']
        description = request.form['description']
        assigned_to = int(request.form['assigned_to'])
        priority = request.form['priority']
        due_date_str = request.form.get('due_date')
        application_id = request.form.get('application_id') or None
        
        # Parse due date
        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, '%Y-%m-%d')
            except ValueError:
                flash('Invalid due date format.', 'danger')
                return redirect(url_for('create_task'))
        
        # Create new task
        new_task = Task(
            title=title,
            description=description,
            assigned_by=user.id,
            assigned_to=assigned_to,
            application_id=int(application_id) if application_id else None,
            priority=priority,
            due_date=due_date
        )
        
        db.session.add(new_task)
        db.session.commit()
        
        # Create notification for student
        notify_task_assignment(new_task)
        db.session.commit()
        
        flash('Task created and assigned successfully!', 'success')
        return redirect(url_for('tasks'))
    
    # GET request - show form
    user = get_current_user()
    students = User.query.filter_by(role='student').all()
    applications = Application.query.filter_by(status='accepted').all()
    
    return render_template('create_task.html', user=user, students=students, applications=applications)

@app.route('/update_task/<int:task_id>', methods=['POST'])
def update_task(task_id):
    """Update task status (Student or Monitor)"""
    if not is_logged_in():
        flash('Access denied.', 'danger')
        return redirect(url_for('login'))
    
    user = get_current_user()
    task = Task.query.get_or_404(task_id)
    
    # Check permissions
    if user.role == 'student' and task.assigned_to != user.id:
        flash('You can only update your own tasks.', 'danger')
        return redirect(url_for('tasks'))
    
    if user.role == 'monitor' and task.assigned_by != user.id:
        flash('You can only update tasks you assigned.', 'danger')
        return redirect(url_for('tasks'))
    
    action = request.form.get('action')
    
    if action == 'start' and user.role == 'student':
        task.status = 'in_progress'
        task.updated_at = datetime.utcnow()
        flash('Task started!', 'success')
    
    elif action == 'submit_for_review' and user.role == 'student':
        task.status = 'ready_for_review'
        task.completion_notes = request.form.get('completion_notes', '')
        task.updated_at = datetime.utcnow()
        
        # Notify monitor that task is ready for review
        notify_task_ready_for_review(task)
        flash('Task submitted for review!', 'success')
    
    elif action == 'approve' and user.role == 'monitor':
        task.status = 'completed'
        task.completed_at = datetime.utcnow()
        task.updated_at = datetime.utcnow()
        
        # Notify student that task was approved
        notify_task_approved(task)
        flash('Task approved!', 'success')
        return jsonify({'success': True})
    
    elif action == 'request_revision' and user.role == 'monitor':
        task.status = 'in_progress'  # Back to in progress
        revision_notes = request.form.get('revision_notes', '')
        # Store revision notes (you might want to add a field for this)
        task.completion_notes = f"REVISION REQUESTED: {revision_notes}\n\n--- Previous notes ---\n{task.completion_notes or ''}"
        task.updated_at = datetime.utcnow()
        
        # Notify student about revision request
        notify_task_revision_requested(task, revision_notes)
        flash('Revision requested!', 'success')
        return jsonify({'success': True})
    
    elif action == 'complete' and user.role == 'student':
        # Legacy direct completion (still supported)
        task.status = 'completed'
        task.completed_at = datetime.utcnow()
        task.completion_notes = request.form.get('completion_notes', '')
        task.updated_at = datetime.utcnow()
        
        # Notify monitor
        notify_task_completion(task)
        flash('Task completed!', 'success')
    
    elif action == 'reopen' and user.role == 'monitor':
        task.status = 'assigned'
        task.completed_at = None
        task.updated_at = datetime.utcnow()
        flash('Task reopened!', 'success')
    
    db.session.commit()
    return redirect(url_for('tasks'))

# Notification Routes
@app.route('/notifications')
def notifications():
    """View all notifications for current user"""
    if not is_logged_in():
        flash('Please login to view notifications.', 'warning')
        return redirect(url_for('login'))
    
    user = get_current_user()
    all_notifications = get_user_notifications(user.id, limit=50)
    
    return render_template('notifications.html', user=user, notifications=all_notifications)

@app.route('/mark_notification_read/<int:notification_id>')
def mark_notification_read(notification_id):
    """Mark a notification as read"""
    if not is_logged_in():
        return redirect(url_for('login'))
    
    user = get_current_user()
    notification = Notification.query.get_or_404(notification_id)
    
    # Check if notification belongs to current user
    if notification.recipient_id != user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('notifications'))
    
    notification.mark_as_read()
    db.session.commit()
    
    return redirect(url_for('notifications'))

@app.route('/mark_all_notifications_read')
def mark_all_notifications_read():
    """Mark all notifications as read for current user"""
    if not is_logged_in():
        return redirect(url_for('login'))
    
    user = get_current_user()
    unread_notifications = Notification.query.filter_by(recipient_id=user.id, is_read=False).all()
    
    for notification in unread_notifications:
        notification.mark_as_read()
    
    db.session.commit()
    flash(f'Marked {len(unread_notifications)} notifications as read.', 'success')
    
    return redirect(url_for('notifications'))

# HR Announcement Route
@app.route('/create_announcement', methods=['GET', 'POST'])
def create_announcement():
    """Create HR announcement (HR only)"""
    if not is_logged_in() or session.get('role') != 'hr':
        flash('Access denied. Only HR staff can create announcements.', 'danger')
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        title = request.form['title']
        message = request.form['message']
        target_audience = request.form['target_audience']
        
        # Determine recipients
        recipient_ids = None
        if target_audience == 'students':
            students = User.query.filter_by(role='student').all()
            recipient_ids = [student.id for student in students]
        elif target_audience == 'monitors':
            monitors = User.query.filter_by(role='monitor').all()
            recipient_ids = [monitor.id for monitor in monitors]
        # If 'all' or any other value, recipient_ids stays None (all users)
        
        # Create notifications
        notify_hr_announcement(title, message, recipient_ids)
        db.session.commit()
        
        flash('Announcement sent successfully!', 'success')
        return redirect(url_for('rh'))
    
    user = get_current_user()
    return render_template('create_announcement.html', user=user)

if __name__ == '__main__':
    print("Starting LEONI Internship Platform with SQLite Database...")
    print("\nDefault Test Credentials:")
    print("Student: username='student1', password='password123'")
    print("HR Staff: username='hr1', password='hr123'")
    print("Monitor: username='monitor1', password='monitor123'")
    print("\nDatabase file: leoni_internships.db")
    print("Server starting at http://localhost:5001")
    app.run(debug=True, host='0.0.0.0', port=5001)
