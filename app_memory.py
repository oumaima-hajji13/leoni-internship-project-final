from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

# Initialize Flask app
app = Flask(__name__, 
           template_folder='frontend/templates',
           static_folder='frontend/static')

# Configure secret key for sessions
app.config['SECRET_KEY'] = 'educational-secret-key-not-for-production'

# Configure session
app.config['SESSION_TYPE'] = 'filesystem'

# Sample data for educational purposes
# In a real application, this would be in a database

# Users data (username -> user_info)
users_db = {
    'student1': {
        'id': 1,
        'username': 'student1',
        'password': generate_password_hash('password123'),
        'email': 'student1@example.com',
        'role': 'student',
        'full_name': 'Alice Johnson',
        'created_at': datetime.now()
    },
    'hr1': {
        'id': 2,
        'username': 'hr1',
        'password': generate_password_hash('hr123'),
        'email': 'hr1@leoni.com',
        'role': 'hr',
        'full_name': 'Bob Wilson',
        'created_at': datetime.now()
    }
}

# Internship offers data
offers_db = [
    {
        'id': 1,
        'title': 'Software Engineering Internship',
        'department': 'IT & Digitalization',
        'category': 'it',
        'description': 'Work on enterprise systems, data analytics, and digital transformation initiatives.',
        'requirements': ['Python', 'Flask', 'JavaScript'],
        'location': 'Sousse, Tunisia',
        'duration': '3 months',
        'status': 'open',
        'date_posted': datetime.now()
    },
    {
        'id': 2,
        'title': 'Mechanical Engineering Internship',
        'department': 'Engineering',
        'category': 'engineering',
        'description': 'Contribute to cutting-edge projects in mechanical engineering.',
        'requirements': ['CAD', 'SolidWorks', 'Engineering Fundamentals'],
        'location': 'Sousse, Tunisia',
        'duration': '4 months',
        'status': 'open',
        'date_posted': datetime.now()
    },
    {
        'id': 3,
        'title': 'Business Analytics Internship',
        'department': 'Business & Management',
        'category': 'business',
        'description': 'Gain insights into global operations, supply chain, and marketing.',
        'requirements': ['Excel', 'Data Analysis', 'Business Strategy'],
        'location': 'Sousse, Tunisia',
        'duration': '3 months',
        'status': 'open',
        'date_posted': datetime.now()
    },
    {
        'id': 4,
        'title': 'Research & Development Internship',
        'department': 'Research & Development',
        'category': 'rd',
        'description': 'Contribute to groundbreaking research and development projects.',
        'requirements': ['Research Methods', 'Innovation', 'Technical Writing'],
        'location': 'Sousse, Tunisia',
        'duration': '6 months',
        'status': 'open',
        'date_posted': datetime.now()
    }
]

# Applications data
applications_db = [
    {
        'id': 1,
        'user_id': 1,  # student1
        'offer_id': 1,  # Software Engineering
        'status': 'pending',
        'submitted_at': datetime.now(),
        'cover_letter': 'I am very interested in this software engineering position...',
        'user_name': 'Alice Johnson',
        'offer_title': 'Software Engineering Internship'
    },
    {
        'id': 2,
        'user_id': 1,  # student1
        'offer_id': 3,  # Business Analytics
        'status': 'accepted',
        'submitted_at': datetime.now(),
        'cover_letter': 'My background in business makes me a perfect fit...',
        'user_name': 'Alice Johnson',
        'offer_title': 'Business Analytics Internship'
    }
]

# Helper functions
def get_user_by_username(username):
    """Get user by username"""
    return users_db.get(username)

def get_offer_by_id(offer_id):
    """Get offer by ID"""
    return next((offer for offer in offers_db if offer['id'] == offer_id), None)

def is_logged_in():
    """Check if user is logged in"""
    return 'user_id' in session

def get_current_user():
    """Get current logged in user"""
    if is_logged_in():
        return next((user for user in users_db.values() if user['id'] == session['user_id']), None)
    return None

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
        
        user = get_user_by_username(username)
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash('Login successful!', 'success')
            
            # Redirect based on role
            if user['role'] == 'student':
                return redirect(url_for('student'))
            elif user['role'] == 'hr':
                return redirect(url_for('rh'))
            elif user['role'] == 'monitor':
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
    selection = request.form.get('role')  # Changed from 'selection' to 'role'
    
    if selection == 'student':
        return redirect(url_for('signup_student'))
    elif selection == 'rh':  # Changed from 'hr' to 'rh' to match the form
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
        
        if username in users_db:
            flash('Username already exists!', 'danger')
            return render_template('signup_form_student.html')
        
        # Check if email already exists
        for user in users_db.values():
            if user['email'] == email:
                flash('Email already registered!', 'danger')
                return render_template('signup_form_student.html')
        
        # Create new user
        new_user_id = len(users_db) + 1
        users_db[username] = {
            'id': new_user_id,
            'username': username,
            'password': generate_password_hash(password),
            'email': email,
            'role': 'student',
            'full_name': full_name,
            'university': university,
            'field_of_study': field_of_study,
            'created_at': datetime.now()
        }
        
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
        
        if username in users_db:
            flash('Username already exists!', 'danger')
            return render_template('signup_form_hr.html')
        
        # Check if email already exists
        for user in users_db.values():
            if user['email'] == email:
                flash('Email already registered!', 'danger')
                return render_template('signup_form_hr.html')
        
        # Validate LEONI email (simple check for educational purposes)
        if not email.endswith('@leoni.com'):
            flash('Please use a valid LEONI email address.', 'danger')
            return render_template('signup_form_hr.html')
        
        # Create new HR user
        new_user_id = len(users_db) + 1
        users_db[username] = {
            'id': new_user_id,
            'username': username,
            'password': generate_password_hash(password),
            'email': email,
            'role': 'hr',
            'full_name': full_name,
            'department': department,
            'employee_id': employee_id,
            'created_at': datetime.now()
        }
        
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
        
        if username in users_db:
            flash('Username already exists!', 'danger')
            return render_template('signup_form_monitor.html')
        
        # Check if email already exists
        for user in users_db.values():
            if user['email'] == email:
                flash('Email already registered!', 'danger')
                return render_template('signup_form_monitor.html')
        
        # Create new monitor user
        new_user_id = len(users_db) + 1
        users_db[username] = {
            'id': new_user_id,
            'username': username,
            'password': generate_password_hash(password),
            'email': email,
            'role': 'monitor',
            'full_name': full_name,
            'company': company,
            'position': position,
            'specialization': specialization,
            'experience_years': experience_years,
            'created_at': datetime.now()
        }
        
        flash('Monitor account created successfully! You can now login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('signup_form_monitor.html')

@app.route('/contact')
def contact():
    """Contact page"""
    return render_template('contact.html')

@app.route('/offers')
def offers():
    """Offers page with optional category filtering"""
    category = request.args.get('category')
    
    if category:
        filtered_offers = [offer for offer in offers_db if offer['category'] == category]
    else:
        filtered_offers = offers_db
    
    return render_template('offers.html', offers=filtered_offers, category=category)

@app.route('/dep')
def dep():
    """Departments page"""
    return render_template('dep.html', offers=offers_db)

@app.route('/student')
def student():
    """Student dashboard"""
    if not is_logged_in() or session.get('role') != 'student':
        flash('Please login as a student to access this page.', 'warning')
        return redirect(url_for('login'))
    
    user = get_current_user()
    # Get user's applications
    user_applications = [app for app in applications_db if app['user_id'] == user['id']]
    
    # Calculate application statistics
    total_applications = len(user_applications)
    pending_applications = len([app for app in user_applications if app['status'] == 'pending'])
    accepted_applications = len([app for app in user_applications if app['status'] == 'accepted'])
    rejected_applications = len([app for app in user_applications if app['status'] == 'rejected'])
    
    # Get available offers (not applied to yet)
    applied_offer_ids = [app['offer_id'] for app in user_applications]
    available_offers = [offer for offer in offers_db if offer['id'] not in applied_offer_ids]
    
    # Recent activity (last 5 applications)
    recent_applications = sorted(user_applications, key=lambda x: x['submitted_at'], reverse=True)[:5]
    
    # Add offer titles to applications for display
    for app in user_applications + recent_applications:
        offer = get_offer_by_id(app['offer_id'])
        app['offer_title'] = offer['title'] if offer else 'Unknown Offer'
        app['offer_department'] = offer['department'] if offer else 'Unknown'
    
    return render_template('student.html', 
                         user=user, 
                         applications=user_applications,
                         total_applications=total_applications,
                         pending_applications=pending_applications,
                         accepted_applications=accepted_applications,
                         rejected_applications=rejected_applications,
                         available_offers=available_offers,
                         recent_applications=recent_applications)

@app.route('/rh')
def rh():
    """HR dashboard"""
    if not is_logged_in() or session.get('role') != 'hr':
        flash('Please login as HR staff to access this page.', 'warning')
        return redirect(url_for('login'))
    
    user = get_current_user()
    
    # Calculate application statistics
    total_applications = len(applications_db)
    pending_applications = len([app for app in applications_db if app['status'] == 'pending'])
    accepted_applications = len([app for app in applications_db if app['status'] == 'accepted'])
    rejected_applications = len([app for app in applications_db if app['status'] == 'rejected'])
    
    # Calculate offer statistics
    total_offers = len(offers_db)
    applications_per_offer = {}
    for offer in offers_db:
        applications_per_offer[offer['id']] = len([app for app in applications_db if app['offer_id'] == offer['id']])
    
    # Get recent applications (last 10)
    recent_applications = sorted(applications_db, key=lambda x: x['submitted_at'], reverse=True)[:10]
    
    # Add user and offer details to applications
    for app in applications_db + recent_applications:
        # Find user details
        user_info = next((user for user in users_db.values() if user['id'] == app['user_id']), None)
        app['user_name'] = user_info['full_name'] if user_info else 'Unknown User'
        app['user_email'] = user_info['email'] if user_info else 'Unknown Email'
        
        # Find offer details
        offer = get_offer_by_id(app['offer_id'])
        app['offer_title'] = offer['title'] if offer else 'Unknown Offer'
        app['offer_department'] = offer['department'] if offer else 'Unknown'
    
    # Statistics by department
    dept_stats = {}
    for offer in offers_db:
        dept = offer['department']
        if dept not in dept_stats:
            dept_stats[dept] = {'offers': 0, 'applications': 0}
        dept_stats[dept]['offers'] += 1
        dept_stats[dept]['applications'] += applications_per_offer[offer['id']]
    
    return render_template('RH.html', 
                         user=user,
                         applications=applications_db, 
                         offers=offers_db,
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
    
    return render_template('applications.html', applications=applications_db)

@app.route('/apply/<int:offer_id>', methods=['GET', 'POST'])
def apply(offer_id):
    """Application form and submission"""
    if not is_logged_in() or session.get('role') != 'student':
        flash('Please login as a student to apply.', 'warning')
        return redirect(url_for('login'))
    
    offer = get_offer_by_id(offer_id)
    if not offer:
        flash('Offer not found.', 'danger')
        return redirect(url_for('offers'))
    
    if request.method == 'POST':
        user = get_current_user()
        
        # Check if user already applied for this offer
        existing_application = next((app for app in applications_db 
                                   if app['user_id'] == user['id'] and app['offer_id'] == offer_id), None)
        
        if existing_application:
            flash('You have already applied for this offer.', 'warning')
            return redirect(url_for('offers'))
        
        # Create new application
        new_application_id = max([app['id'] for app in applications_db], default=0) + 1
        new_application = {
            'id': new_application_id,
            'user_id': user['id'],
            'offer_id': offer_id,
            'status': 'pending',
            'submitted_at': datetime.now(),
            'cover_letter': request.form.get('cover_letter', ''),
            'user_name': user['full_name'],
            'offer_title': offer['title']
        }
        
        applications_db.append(new_application)
        flash('Application submitted successfully!', 'success')
        return redirect(url_for('application_status'))
    
    return render_template('application_form.html', offer=offer)

@app.route('/application_status')
def application_status():
    """Application status page"""
    if not is_logged_in():
        flash('Please login to view application status.', 'warning')
        return redirect(url_for('login'))
    
    user = get_current_user()
    
    if user['role'] == 'student':
        # Get user's applications with full details
        user_applications = []
        for app in applications_db:
            if app['user_id'] == user['id']:
                # Add offer details
                offer = get_offer_by_id(app['offer_id'])
                app_with_details = app.copy()
                app_with_details['offer_title'] = offer['title'] if offer else 'Unknown Offer'
                app_with_details['offer_department'] = offer['department'] if offer else 'Unknown'
                app_with_details['offer_location'] = offer['location'] if offer else 'Unknown'
                user_applications.append(app_with_details)
        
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
    all_applications = applications_db
    
    return render_template('monitor.html', user=user, applications=all_applications)

@app.route('/manage_application', methods=['POST'])
def manage_application():
    """Handle application management actions from HR"""
    if not is_logged_in() or session.get('role') != 'hr':
        flash('Access denied.', 'danger')
        return redirect(url_for('login'))
    
    action = request.form.get('action')
    app_id = int(request.form.get('application_id'))
    
    # Find and update application
    for application in applications_db:
        if application['id'] == app_id:
            if action == 'accept':
                application['status'] = 'accepted'
                flash('Application accepted.', 'success')
            elif action == 'reject':
                application['status'] = 'rejected'
                flash('Application rejected.', 'info')
            break
    
    return redirect(url_for('rh'))

@app.route('/update_application_status/<int:application_id>', methods=['POST'])
def update_application_status(application_id):
    """Update application status"""
    if not is_logged_in() or session.get('role') != 'hr':
        flash('Access denied.', 'danger')
        return redirect(url_for('login'))
    
    new_status = request.form.get('status')
    
    # Find and update application
    for application in applications_db:
        if application['id'] == application_id:
            application['status'] = new_status
            flash(f'Application status updated to {new_status}.', 'success')
            break
    
    return redirect(url_for('applications'))

if __name__ == '__main__':
    print("Starting LEONI Internship Platform...")
    print("\nTest Credentials:")
    print("Student: username='student1', password='password123'")
    print("HR Staff: username='hr1', password='hr123'")
    print("\nServer starting at http://localhost:5001")
    app.run(debug=True, host='0.0.0.0', port=5001)