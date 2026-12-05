from app import create_app
from models import db, User
from werkzeug.security import generate_password_hash

app = create_app()
app.app_context().push()

db.create_all()

# create default admin if not exists
admin_email = 'admin@example.com'
admin = User.query.filter_by(email=admin_email).first()
if not admin:
    admin = User(name='Admin', email=admin_email, password_hash=generate_password_hash('adminpass'), is_admin=True)
    db.session.add(admin)
    db.session.commit()
    print('Created admin user: admin@example.com / adminpass')
else:
    print('Admin already exists.')
