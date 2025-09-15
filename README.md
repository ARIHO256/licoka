# Licoka School Management System

A comprehensive Django-based school management system designed to handle student admissions, registration, financial management, assessments, and boarding operations for secondary schools in Uganda.

## 🏫 Project Overview

The Licoka School Management System is a full-featured web application built with Django that streamlines school operations including:

- *Student Admissions Management* - Complete application processing and approval workflow
- *Student Registration* - Class assignment and subject selection
- *Financial Management* - Fee structures, payment tracking, and clearance systems
- *Assessment System* - Exam management and result processing
- *Boarding Management* - Dormitory approval and management
- *User Management* - Role-based access control for different staff members

## 🏗️ Software Architecture

### Architecture Style: *Layered Architecture (N-Tier Architecture)*

The system follows a *Layered Architecture* pattern with clear separation of concerns across multiple tiers:

#### *1. Presentation Layer (Tier 1)*
- *Technology*: Django Templates (HTML/CSS/JavaScript)
- *Components*:
  - Static files (CSS, JS, images)
  - Bootstrap 4 for responsive UI
  - AdminLTE theme integration
  - Custom templates for each module
- *Responsibilities*:
  - User interface rendering
  - Form presentation
  - Data visualization
  - User interaction handling

#### *2. Application Layer (Tier 2)*
- *Technology*: Django Views and URL Routing
- *Components*:
  - Function-based views
  - Class-based views (CBV)
  - URL patterns and routing
  - Form handling and validation
- *Responsibilities*:
  - Business logic implementation
  - Request processing
  - Data validation
  - User authentication and authorization
  - API endpoints for AJAX requests

#### *3. Business Logic Layer (Tier 3)*
- *Technology*: Django Models and Services
- *Components*:
  - Model definitions
  - Business rules and constraints
  - Data relationships
  - Custom model methods
- *Responsibilities*:
  - Data modeling
  - Business rule enforcement
  - Data integrity maintenance
  - Complex business operations

#### *4. Data Access Layer (Tier 4)*
- *Technology*: Django ORM with SQLite
- *Components*:
  - Database models
  - Query optimization
  - Data migrations
  - Database constraints
- *Responsibilities*:
  - Data persistence
  - Database operations
  - Data retrieval and storage
  - Transaction management

#### *5. Infrastructure Layer (Tier 5)*
- *Technology*: Django Framework, Web Server
- *Components*:
  - Django settings and configuration
  - Middleware stack
  - Static file serving
  - Media file handling
- *Responsibilities*:
  - System configuration
  - Security middleware
  - File management
  - Performance optimization

### *Additional Architectural Patterns Used:*

#### *1. Model-View-Template (MVT) Pattern*
- *Models*: Data layer with business logic
- *Views*: Application logic and request handling
- *Templates*: Presentation layer

#### *2. Repository Pattern*
- Django ORM acts as a repository abstraction
- Centralized data access through model managers

#### *3. Factory Pattern*
- Used in model methods for generating unique identifiers
- Example: generate_admission_number(), generate_receipt_number()

#### *4. Observer Pattern*
- Django signals for model events
- Automatic updates when related models change

## 📁 Project Structure


licoka/
├── inventoryptoject/          # Main Django project configuration
│   ├── settings.py            # Project settings and configuration
│   ├── urls.py               # Main URL routing
│   ├── wsgi.py               # WSGI configuration
│   └── asgi.py               # ASGI configuration for WebSockets
├── admissions/               # Student admissions module
│   ├── models.py             # Application and subject models
│   ├── views.py              # Admission processing views
│   ├── forms.py              # Application forms
│   └── urls.py               # Admission URL patterns
├── registration/             # Student registration module
│   ├── models.py             # Student and class models
│   ├── views.py              # Registration views
│   ├── forms.py              # Registration forms
│   └── urls.py               # Registration URL patterns
├── financials/               # Financial management module
│   ├── models.py             # Fee and payment models
│   ├── views.py              # Financial views
│   ├── forms.py              # Payment forms
│   └── templatetags/         # Custom template tags
├── assessments/              # Assessment and exam module
│   ├── models.py             # Exam and result models
│   ├── views.py              # Assessment views
│   └── forms.py              # Assessment forms
├── boarding/                 # Boarding management module
│   ├── models.py             # Boarding approval models
│   └── views.py              # Boarding views
├── school_management/        # General school management
├── user/                     # User management module
│   ├── models.py             # User profile models
│   ├── views.py              # User authentication views
│   └── forms.py              # User forms
├── common/                   # Shared utilities
│   └── context_processors.py # Global context processors
├── templates/                # HTML templates
│   ├── base.html             # Base template
│   ├── admissions/           # Admission templates
│   ├── registration/         # Registration templates
│   ├── financials/           # Financial templates
│   └── site/                 # Public site templates
├── static/                   # Static files (CSS, JS, images)
├── media/                    # User uploaded files
└── manage.py                 # Django management script


## 🛠️ Technology Stack

### *Backend Technologies*
- *Django 5.0.6* - Web framework
- *Python 3.x* - Programming language
- *SQLite* - Database (development)
- *Django ORM* - Object-relational mapping

### *Frontend Technologies*
- *HTML5* - Markup language
- *CSS3* - Styling
- *JavaScript* - Client-side scripting
- *Bootstrap 4* - CSS framework
- *AdminLTE* - Admin dashboard theme
- *jQuery* - JavaScript library

### *Additional Libraries*
- *Django Crispy Forms* - Form rendering
- *Django Widget Tweaks* - Form widget customization
- *Pillow* - Image processing
- *Channels* - WebSocket support
- *Num2words* - Number to words conversion

## 🚀 Installation and Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)
- Git

### Installation Steps

1. *Clone the repository*
   bash
   git clone <repository-url>
   cd licoka
   

2. *Create a virtual environment*
   bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   

3. *Install dependencies*
   bash
   pip install -r requirements.txt
   

4. *Run database migrations*
   bash
   python manage.py makemigrations
   python manage.py migrate
   

5. *Create a superuser*
   bash
   python manage.py createsuperuser
   

6. *Run the development server*
   bash
   python manage.py runserver
   

7. *Access the application*
   - Main site: http://127.0.0.1:8000/
   - Admin panel: http://127.0.0.1:8000/admin/

## 👥 User Roles and Permissions

The system implements role-based access control with the following user roles:

### *1. Headteacher*
- Full system access
- Application approval/rejection
- Student registration management
- Financial oversight

### *2. Deputy of Studies (DOS)*
- Academic management
- Subject assignment
- Exam management
- Student registration

### *3. Bursar*
- Financial management
- Fee structure management
- Payment processing
- Clearance card generation

### *4. Class Teacher*
- Student registration for assigned classes
- View class-specific data
- Limited administrative access

### *5. Teacher*
- Subject management
- Result entry
- Limited system access

### *6. Warden*
- Boarding management
- Dormitory approvals

## 📊 Key Features

### *Student Admissions*
- Online application submission
- Document upload (photos, certificates, pass slips)
- Parent/guardian information management
- Application status tracking
- Automatic admission number generation

### *Student Registration*
- Class assignment and stream management
- Subject selection (compulsory and optional)
- Class permit generation
- Term-based registration

### *Financial Management*
- Flexible fee structure configuration
- Payment tracking and receipt generation
- Financial clearance system
- Meal card and student pass generation
- Payment percentage tracking

### *Assessment System*
- Exam creation and management
- Result entry and grading
- Performance tracking
- Grade calculation (A, B, C, D, F)

### *Boarding Management*
- Boarding approval workflow
- Dormitory management
- Student accommodation tracking

## 🔧 Configuration

### *Database Configuration*
The system uses SQLite by default for development. For production, update the database settings in inventoryptoject/settings.py:

python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',  # or mysql
        'NAME': 'your_database_name',
        'USER': 'your_username',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}


### *Email Configuration*
Email settings are configured in settings.py for notifications and communications.

### *Media and Static Files*
- Static files are served from the static/ directory
- Media files (uploads) are stored in the media/ directory
- Configure proper static file serving for production

## 🚀 Deployment

### *Production Deployment Checklist*
1. Set DEBUG = False in settings
2. Configure proper database (PostgreSQL/MySQL)
3. Set up static file serving (nginx/Apache)
4. Configure media file handling
5. Set up proper logging
6. Configure email backend
7. Set up SSL certificates
8. Configure backup strategies

### *Environment Variables*
For production, use environment variables for sensitive settings:
- SECRET_KEY
- DATABASE_URL
- EMAIL_HOST_PASSWORD
- DEBUG

## 📝 API Documentation

The system provides several API endpoints for AJAX operations:

### *Admissions API*
- GET /admissions/get_classes/ - Get classes by level
- GET /admissions/get_subjects/ - Get subjects by level
- POST /admissions/application_approve/ - Approve application
- POST /admissions/application_reject/ - Reject application

### *Registration API*
- GET /registration/search_applications/ - Search approved applications
- GET /registration/print_permit/<permit_id>/ - Print class permit

## 🧪 Testing

Run the test suite:
bash
python manage.py test


## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Support

For support and questions, please contact the development team or create an issue in the repository.

## 🔄 Version History

- *v1.0.0* - Initial release with core functionality
- *v1.1.0* - Added financial management features
- *v1.2.0* - Enhanced assessment system
- *v1.3.0* - Added boarding management

---

*Note*: This system is specifically designed for Ugandan secondary schools and follows the local education system structure and requirements.