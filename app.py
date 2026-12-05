from flask import Flask, render_template, redirect, url_for, request, flash
from config import Config
from models import db, User, Opportunity, Application, Competition, Submission
from forms import RegisterForm, LoginForm, OpportunityForm, CompetitionForm
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import LoginManager, login_user, current_user, logout_user, login_required
import os

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = 'login'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    @app.route('/')
    def index():
        opps = Opportunity.query.order_by(Opportunity.created_at.desc()).limit(6).all()
        comps = Competition.query.order_by(Competition.created_at.desc()).limit(4).all()
        return render_template('index.html', opportunities=opps, competitions=comps)

    @app.route('/register', methods=['GET','POST'])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        form = RegisterForm()
        if form.validate_on_submit():
            existing = User.query.filter_by(email=form.email.data).first()
            if existing:
                flash('Email already registered. Please login.', 'warning')
                return redirect(url_for('login'))
            user = User(
                name=form.name.data,
                email=form.email.data,
                password_hash=generate_password_hash(form.password.data),
                skills=form.skills.data
            )
            db.session.add(user)
            db.session.commit()
            flash('Registration successful. Please login.', 'success')
            return redirect(url_for('login'))
        return render_template('register.html', form=form)

    @app.route('/login', methods=['GET','POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        form = LoginForm()
        if form.validate_on_submit():
            user = User.query.filter_by(email=form.email.data).first()
            if user and check_password_hash(user.password_hash, form.password.data):
                login_user(user)
                flash('Logged in successfully.', 'success')
                return redirect(url_for('dashboard'))
            flash('Invalid credentials.', 'danger')
        return render_template('login.html', form=form)

    @app.route('/logout')
    def logout():
        logout_user()
        return redirect(url_for('index'))

    @app.route('/dashboard')
    @login_required
    def dashboard():
        # matched opportunities by tag/skill overlap
        user_skills = current_user.skills_list()
        matched = []
        if user_skills:
            all_opps = Opportunity.query.all()
            for o in all_opps:
                if set(user_skills) & set(o.tags_list()):
                    matched.append(o)
        applications = Application.query.filter_by(user_id=current_user.id).all()
        return render_template('dashboard.html', matched=matched, applications=applications)

    @app.route('/profile', methods=['GET','POST'])
    @login_required
    def profile():
        if request.method == 'POST':
            # update skills
            skills = request.form.get('skills','')
            current_user.skills = skills
            db.session.commit()
            flash('Profile updated.', 'success')
            return redirect(url_for('profile'))
        matched = []
        if current_user.skills:
            for o in Opportunity.query.all():
                if set(current_user.skills_list()) & set(o.tags_list()):
                    matched.append(o)
        return render_template('profile.html', matched=matched)

    @app.route('/opportunities')
    def opportunities():
        q = request.args.get('q','').strip().lower()
        if q:
            opps = Opportunity.query.filter(
                Opportunity.title.ilike(f'%{q}%') | Opportunity.tags.ilike(f'%{q}%')
            ).all()
        else:
            opps = Opportunity.query.order_by(Opportunity.created_at.desc()).all()
        return render_template('opportunities.html', opportunities=opps, q=q)

    @app.route('/opportunity/<int:opp_id>')
    def opportunity_detail(opp_id):
        o = Opportunity.query.get_or_404(opp_id)
        return render_template('opportunity_detail.html', opp=o)

    @app.route('/apply/<int:opp_id>', methods=['POST'])
    @login_required
    def apply(opp_id):
        o = Opportunity.query.get_or_404(opp_id)
        existing = Application.query.filter_by(user_id=current_user.id, opportunity_id=o.id).first()
        if existing:
            flash('You have already applied.', 'info')
        else:
            apprec = Application(user_id=current_user.id, opportunity_id=o.id)
            db.session.add(apprec)
            db.session.commit()
            flash('Application submitted.', 'success')
        return redirect(url_for('dashboard'))

    # Admin routes
    def admin_required(f):
        from functools import wraps
        @wraps(f)
        def decorated(*args, **kwargs):
            if not current_user.is_authenticated or not current_user.is_admin:
                flash('Admin access required.', 'danger')
                return redirect(url_for('login'))
            return f(*args, **kwargs)
        return decorated

    @app.route('/admin')
    @login_required
    @admin_required
    def admin_panel():
        opps = Opportunity.query.order_by(Opportunity.created_at.desc()).all()
        comps = Competition.query.order_by(Competition.created_at.desc()).all()
        return render_template('admin_panel.html', opportunities=opps, competitions=comps)

    @app.route('/admin/opportunity/create', methods=['GET','POST'])
    @login_required
    @admin_required
    def admin_create_opportunity():
        form = OpportunityForm()
        if form.validate_on_submit():
            o = Opportunity(
                title=form.title.data,
                company=form.company.data,
                tags=form.tags.data,
                description=form.description.data
            )
            db.session.add(o)
            db.session.commit()
            flash('Opportunity created.', 'success')
            return redirect(url_for('admin_panel'))
        return render_template('admin_opportunity_form.html', form=form)

    @app.route('/admin/competition/create', methods=['GET','POST'])
    @login_required
    @admin_required
    def admin_create_competition():
        form = CompetitionForm()
        if form.validate_on_submit():
            c = Competition(
                title=form.title.data,
                summary=form.summary.data,
                tags=form.tags.data
            )
            db.session.add(c)
            db.session.commit()
            flash('Competition created.', 'success')
            return redirect(url_for('admin_panel'))
        return render_template('admin_competition_form.html', form=form)

    @app.route('/competitions')
    def competitions():
        comps = Competition.query.order_by(Competition.created_at.desc()).all()
        return render_template('competitions.html', competitions=comps)

    @app.route('/competition/<int:cid>')
    def competition_detail(cid):
        c = Competition.query.get_or_404(cid)
        return render_template('competition_detail.html', competition=c)

    @app.route('/competition/<int:cid>/submit', methods=['POST'])
    @login_required
    def competition_submit(cid):
        c = Competition.query.get_or_404(cid)
        content = request.form.get('content','').strip()
        submission = Submission(competition_id=c.id, user_id=current_user.id, content=content)
        db.session.add(submission)
        db.session.commit()
        flash('Submission received.', 'success')
        return redirect(url_for('competition_detail', cid=cid))

    return app

if __name__ == '__main__':
    app = create_app()
    # For debugging locally; use a proper WSGI server in production
    app.run(debug=True)
