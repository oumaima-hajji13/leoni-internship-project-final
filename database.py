from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash

# Initialize SQLAlchemy
db = SQLAlchemy()

class User(db.Model):
    """User model for students, HR staff, and monitors"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'student', 'hr', 'monitor'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Student-specific fields
    university = db.Column(db.String(120), nullable=True)
    field_of_study = db.Column(db.String(120), nullable=True)
    
    # HR-specific fields
    department = db.Column(db.String(120), nullable=True)
    employee_id = db.Column(db.String(50), nullable=True)
    
    # Monitor-specific fields
    company = db.Column(db.String(120), nullable=True)
    position = db.Column(db.String(120), nullable=True)
    specialization = db.Column(db.String(120), nullable=True)
    experience_years = db.Column(db.String(20), nullable=True)
    
    # Relationships
    applications = db.relationship('Application', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<User {self.username}>'
    
    def check_password(self, password):
        """Check if provided password matches hash"""
        from werkzeug.security import check_password_hash
        return check_password_hash(self.password_hash, password)

class Offer(db.Model):
    """Internship offer model"""
    __tablename__ = 'offers'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)  # 'it', 'engineering', 'business', 'rd'
    description = db.Column(db.Text, nullable=False)
    requirements = db.Column(db.Text, nullable=True)  # JSON string of requirements list
    location = db.Column(db.String(100), nullable=False)
    duration = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), default='open')  # 'open', 'closed'
    date_posted = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    applications = db.relationship('Application', backref='offer', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Offer {self.title}>'
    
    def get_requirements_list(self):
        """Get requirements as a list"""
        import json
        if self.requirements:
            try:
                return json.loads(self.requirements)
            except:
                return []
        return []
    
    def set_requirements_list(self, req_list):
        """Set requirements from a list"""
        import json
        self.requirements = json.dumps(req_list)

class Application(db.Model):
    """Application model linking users to offers"""
    __tablename__ = 'applications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True) # Can be null for anonymous applications
    offer_id = db.Column(db.Integer, db.ForeignKey('offers.id'), nullable=False)
    
    # Fields for anonymous applications
    applicant_name = db.Column(db.String(120), nullable=True)
    applicant_email = db.Column(db.String(120), nullable=True)
    applicant_phone = db.Column(db.String(20), nullable=True)
    internship_start_date = db.Column(db.Date, nullable=True)
    applicant_faculty = db.Column(db.String(120), nullable=True)
    cv_path = db.Column(db.String(255), nullable=True)

    status = db.Column(db.String(20), default='pending')  # 'pending', 'accepted', 'rejected'
    cover_letter = db.Column(db.Text, nullable=True)
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        if self.user_id:
            return f'<Application {self.id}: User {self.user_id} -> Offer {self.offer_id}>'
        else:
            return f'<Application {self.id}: Anonymous ({self.applicant_email}) -> Offer {self.offer_id}>'

class Task(db.Model):
    """Task model for monitor-student task assignments"""
    __tablename__ = 'tasks'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    assigned_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)  # Monitor who assigned
    assigned_to = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)  # Student assigned to
    application_id = db.Column(db.Integer, db.ForeignKey('applications.id'), nullable=True)  # Related application
    status = db.Column(db.String(20), default='assigned')  # 'assigned', 'in_progress', 'completed', 'overdue'
    priority = db.Column(db.String(10), default='medium')  # 'low', 'medium', 'high', 'urgent'
    due_date = db.Column(db.DateTime, nullable=True)
    completion_notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    monitor = db.relationship('User', foreign_keys=[assigned_by], backref='assigned_tasks')
    student = db.relationship('User', foreign_keys=[assigned_to], backref='received_tasks')
    application = db.relationship('Application', backref='tasks')
    
    def __repr__(self):
        return f'<Task {self.id}: {self.title}>'

class Notification(db.Model):
    """Notification model for cross-role communications"""
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    recipient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)  # Who receives it
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)  # Who sent it (can be system)
    type = db.Column(db.String(50), nullable=False)  # 'task_assigned', 'task_completed', 'application_update', 'hr_announcement'
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    related_task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'), nullable=True)
    related_application_id = db.Column(db.Integer, db.ForeignKey('applications.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    read_at = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    recipient = db.relationship('User', foreign_keys=[recipient_id], backref='notifications')
    sender = db.relationship('User', foreign_keys=[sender_id], backref='sent_notifications')
    task = db.relationship('Task', backref='notifications')
    application = db.relationship('Application', backref='notifications')
    
    def __repr__(self):
        return f'<Notification {self.id}: {self.title}>'
    
    def mark_as_read(self):
        """Mark notification as read"""
        self.is_read = True
        self.read_at = datetime.utcnow()

class Session(db.Model):
    """Session model for persistent session storage"""
    __tablename__ = 'sessions'
    
    id = db.Column(db.String(255), primary_key=True)
    data = db.Column(db.LargeBinary, nullable=False)
    expiry = db.Column(db.DateTime, nullable=False)
    
    def __repr__(self):
        return f'<Session {self.id}>'

# Helper functions for notifications
def create_notification(recipient_id, type, title, message, sender_id=None, task_id=None, application_id=None):
    """Helper function to create notifications"""
    notification = Notification(
        recipient_id=recipient_id,
        sender_id=sender_id,
        type=type,
        title=title,
        message=message,
        related_task_id=task_id,
        related_application_id=application_id
    )
    db.session.add(notification)
    return notification

def notify_task_assignment(task):
    """Create notification when task is assigned to student"""
    monitor = User.query.get(task.assigned_by)
    return create_notification(
        recipient_id=task.assigned_to,
        sender_id=task.assigned_by,
        type='task_assigned',
        title=f'New Task Assigned: {task.title}',
        message=f'{monitor.full_name} has assigned you a new task: "{task.title}". Due: {task.due_date.strftime("%Y-%m-%d") if task.due_date else "No due date"}',
        task_id=task.id
    )

def notify_task_completion(task):
    """Create notification when student completes a task"""
    student = User.query.get(task.assigned_to)
    return create_notification(
        recipient_id=task.assigned_by,
        sender_id=task.assigned_to,
        type='task_completed',
        title=f'Task Completed: {task.title}',
        message=f'{student.full_name} has completed the task: "{task.title}". Completion notes: {task.completion_notes or "No notes provided"}',
        task_id=task.id
    )

def notify_task_ready_for_review(task):
    """Create notification when student submits task for review"""
    student = User.query.get(task.assigned_to)
    return create_notification(
        recipient_id=task.assigned_by,
        sender_id=task.assigned_to,
        type='task_ready_for_review',
        title=f'Task Ready for Review: {task.title}',
        message=f'{student.full_name} has submitted the task "{task.title}" for your review. Please check their work and provide feedback.',
        task_id=task.id
    )

def notify_task_approved(task):
    """Create notification when monitor approves a task"""
    monitor = User.query.get(task.assigned_by)
    return create_notification(
        recipient_id=task.assigned_to,
        sender_id=task.assigned_by,
        type='task_approved',
        title=f'Task Approved: {task.title}',
        message=f'{monitor.full_name} has approved your task: "{task.title}". Great work!',
        task_id=task.id
    )

def notify_task_revision_requested(task, revision_notes):
    """Create notification when monitor requests task revision"""
    monitor = User.query.get(task.assigned_by)
    return create_notification(
        recipient_id=task.assigned_to,
        sender_id=task.assigned_by,
        type='task_revision_requested',
        title=f'Revision Requested: {task.title}',
        message=f'{monitor.full_name} has requested revisions for your task: "{task.title}". Feedback: {revision_notes}',
        task_id=task.id
    )

def notify_application_update(application, old_status, new_status):
    """Create notification when application status changes"""
    return create_notification(
        recipient_id=application.user_id,
        type='application_update',
        title=f'Application Status Updated',
        message=f'Your application for "{application.offer.title}" has been updated from "{old_status}" to "{new_status}".',
        application_id=application.id
    )

def notify_hr_announcement(title, message, recipient_ids=None):
    """Create HR announcements for all users or specific recipients"""
    notifications = []
    if recipient_ids is None:
        # Send to all users
        users = User.query.all()
        recipient_ids = [user.id for user in users]
    
    for recipient_id in recipient_ids:
        notification = create_notification(
            recipient_id=recipient_id,
            type='hr_announcement',
            title=title,
            message=message
        )
        notifications.append(notification)
    
    return notifications

def get_user_notifications(user_id, limit=50):
    """Get notifications for a specific user"""
    notifications = Notification.query.filter_by(recipient_id=user_id).order_by(
        Notification.created_at.desc()
    ).limit(limit).all()
    return notifications

def get_unread_notification_count(user_id):
    """Get count of unread notifications for a user"""
    return Notification.query.filter_by(recipient_id=user_id, is_read=False).count()

def init_db(app):
    """Initialize database with sample data"""
    db.init_app(app)
    
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Check if data already exists
        if User.query.count() > 0:
            print("Database already initialized with data.")
            return
        
        print("Initializing database with sample data...")
        
        # Create sample users
        student1 = User(
            username='student1',
            email='student1@example.com',
            password_hash=generate_password_hash('password123'),
            full_name='Alice Johnson',
            role='student',
            university='University of Sousse',
            field_of_study='Computer Science'
        )
        
        hr1 = User(
            username='hr1',
            email='hr1@leoni.com',
            password_hash=generate_password_hash('hr123'),
            full_name='Bob Wilson',
            role='hr',
            department='Human Resources',
            employee_id='HR001'
        )
        
        monitor1 = User(
            username='monitor1',
            email='monitor1@company.com',
            password_hash=generate_password_hash('monitor123'),
            full_name='Carol Smith',
            role='monitor',
            company='LEONI Tunisia',
            position='Senior Engineer',
            specialization='Engineering',
            experience_years='10+'
        )
        
        db.session.add_all([student1, hr1, monitor1])
        
        # Create sample offers
        offers_data = [
            {
                'title': 'Software Engineering Internship',
                'department': 'IT & Digitalization',
                'category': 'it',
                'description': 'Work on enterprise systems, data analytics, and digital transformation initiatives.',
                'requirements': ['Python', 'Flask', 'JavaScript'],
                'location': 'Sousse, Tunisia',
                'duration': '3 months'
            },
            {
                'title': 'Mechanical Engineering Internship',
                'department': 'Engineering',
                'category': 'engineering',
                'description': 'Contribute to cutting-edge projects in mechanical engineering.',
                'requirements': ['CAD', 'SolidWorks', 'Engineering Fundamentals'],
                'location': 'Sousse, Tunisia',
                'duration': '4 months'
            },
            {
                'title': 'Business Analytics Internship',
                'department': 'Business & Management',
                'category': 'business',
                'description': 'Gain insights into global operations, supply chain, and marketing.',
                'requirements': ['Excel', 'Data Analysis', 'Business Strategy'],
                'location': 'Sousse, Tunisia',
                'duration': '3 months'
            },
            {
                'title': 'Research & Development Internship',
                'department': 'Research & Development',
                'category': 'rd',
                'description': 'Contribute to groundbreaking research and development projects.',
                'requirements': ['Research Methods', 'Innovation', 'Technical Writing'],
                'location': 'Sousse, Tunisia',
                'duration': '6 months'
            }
        ]
        
        for offer_data in offers_data:
            requirements_list = offer_data.pop('requirements')
            offer = Offer(**offer_data)
            offer.set_requirements_list(requirements_list)
            db.session.add(offer)
        
        # Commit users and offers first
        db.session.commit()
        
        # Create sample applications
        app1 = Application(
            user_id=student1.id,
            offer_id=1,  # Software Engineering
            status='pending',
            cover_letter='I am very interested in this software engineering position and believe my skills in Python and web development make me a great fit.',
        )
        
        app2 = Application(
            user_id=student1.id,
            offer_id=3,  # Business Analytics
            status='accepted',
            cover_letter='My background in business analysis and data visualization aligns perfectly with this opportunity.',
        )
        
        db.session.add_all([app1, app2])
        db.session.commit()
        
        # Create sample tasks
        task1 = Task(
            title='Complete Onboarding Documentation',
            description='Please complete all onboarding forms and read the company handbook. Submit signed documents by the due date.',
            assigned_by=monitor1.id,
            assigned_to=student1.id,
            application_id=app1.id,
            priority='high',
            due_date=datetime.utcnow() + timedelta(days=3)
        )
        
        task2 = Task(
            title='Weekly Progress Report',
            description='Submit your weekly progress report including completed tasks, current challenges, and next week\'s goals.',
            assigned_by=monitor1.id,
            assigned_to=student1.id,
            application_id=app1.id,
            priority='medium',
            due_date=datetime.utcnow() + timedelta(days=7)
        )
        
        db.session.add_all([task1, task2])
        db.session.commit()
        
        # Create sample notifications
        notify_task_assignment(task1)
        notify_task_assignment(task2)
        
        # HR announcement notification
        notify_hr_announcement(
            title='Welcome to LEONI Internship Program!',
            message='Welcome to the LEONI internship program! We are excited to have you join our team. Please check your assigned tasks and complete your onboarding process.'
        )
        
        db.session.commit()
        
        print("Database initialized successfully!")
        print("Sample users created:")
        print("- Student: username='student1', password='password123'")
        print("- HR Staff: username='hr1', password='hr123'")
        print("- Monitor: username='monitor1', password='monitor123'")
        print("Sample tasks and notifications created!")