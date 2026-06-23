import os
from flask import Flask, render_template, redirect, url_for, request, flash, session, g
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, TextAreaField, SubmitField, FileField
from wtforms.validators import DataRequired, Email, Length
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///medimate.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'change-this-secret-key'
app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

if not os.path.isdir(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db = SQLAlchemy(app)

class Role(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_typename = db.Column(db.String(50), nullable=False)
    users = db.relationship('UserDetail', backref='role', lazy=True)

class Country(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    country_name = db.Column(db.String(100), nullable=False)
    states = db.relationship('State', backref='country', lazy=True)

class State(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    country_id = db.Column(db.Integer, db.ForeignKey('country.id'), nullable=False)
    state_name = db.Column(db.String(100), nullable=False)
    cities = db.relationship('City', backref='state', lazy=True)

class City(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    state_id = db.Column(db.Integer, db.ForeignKey('state.id'), nullable=False)
    city_name = db.Column(db.String(100), nullable=False)
    addresses = db.relationship('UserAddress', backref='city', lazy=True)

class UserDetail(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    u_name = db.Column(db.String(100), nullable=False)
    u_dp = db.Column(db.String(200), nullable=True)
    u_gender = db.Column(db.String(20), nullable=False)
    u_email = db.Column(db.String(120), unique=True, nullable=False)
    u_phone = db.Column(db.String(30), nullable=False)
    u_type = db.Column(db.Integer, db.ForeignKey('role.id'), nullable=False)
    u_status = db.Column(db.Integer, default=0)
    password_hash = db.Column(db.String(255), nullable=False)
    addresses = db.relationship('UserAddress', backref='user', lazy=True)
    feedbacks = db.relationship('FeedbackDetails', backref='user', lazy=True)
    complaints = db.relationship('ComplainDetails', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class UserAddress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    u_id = db.Column(db.Integer, db.ForeignKey('user_detail.id'), nullable=False)
    buildingname = db.Column(db.String(120), nullable=True)
    street_name = db.Column(db.String(120), nullable=True)
    city_id = db.Column(db.Integer, db.ForeignKey('city.id'), nullable=False)
    pin_code = db.Column(db.String(20), nullable=False)

class GadgetCategory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    cat_name = db.Column(db.String(120), nullable=False)
    cat_picture = db.Column(db.String(200), nullable=True)
    cat_description = db.Column(db.Text, nullable=True)
    category_added = db.Column(db.DateTime, default=datetime.utcnow)

class FeedbackDetails(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    f_title = db.Column(db.String(150), nullable=False)
    f_description = db.Column(db.Text, nullable=False)
    f_by = db.Column(db.Integer, db.ForeignKey('user_detail.id'), nullable=False)
    f_on = db.Column(db.DateTime, default=datetime.utcnow)

class ComplainDetails(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    c_name = db.Column(db.String(150), nullable=False)
    c_detail = db.Column(db.Text, nullable=False)
    c_photo = db.Column(db.String(200), nullable=True)
    c_by = db.Column(db.Integer, db.ForeignKey('user_detail.id'), nullable=False)
    c_on = db.Column(db.DateTime, default=datetime.utcnow)

class RegisterForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(max=100)])
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    phone = StringField('Phone', validators=[DataRequired(), Length(max=30)])
    gender = SelectField('Gender', choices=[('Male', 'Male'), ('Female', 'Female')], validators=[DataRequired()])
    role = SelectField('Role', choices=[], coerce=int, validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    submit = SubmitField('Register')

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class ProfileForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(max=100)])
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    phone = StringField('Phone', validators=[DataRequired(), Length(max=30)])
    gender = SelectField('Gender', choices=[('Male', 'Male'), ('Female', 'Female')], validators=[DataRequired()])
    role = SelectField('Role', choices=[], coerce=int, validators=[DataRequired()])
    submit = SubmitField('Save Profile')

class AddressForm(FlaskForm):
    buildingname = StringField('Building Name', validators=[Length(max=120)])
    street_name = StringField('Street Name', validators=[Length(max=120)])
    city_id = SelectField('City', choices=[], coerce=int, validators=[DataRequired()])
    pin_code = StringField('Pin Code', validators=[DataRequired(), Length(max=20)])
    submit = SubmitField('Add Address')

class CategoryForm(FlaskForm):
    cat_name = StringField('Name', validators=[DataRequired(), Length(max=120)])
    cat_description = TextAreaField('Description', validators=[Length(max=500)])
    submit = SubmitField('Add Category')

class FeedbackForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired(), Length(max=150)])
    description = TextAreaField('Description', validators=[DataRequired()])
    submit = SubmitField('Send Feedback')

class ComplaintForm(FlaskForm):
    name = StringField('Title', validators=[DataRequired(), Length(max=150)])
    detail = TextAreaField('Details', validators=[DataRequired()])
    photo = FileField('Photo')
    submit = SubmitField('Submit Complaint')

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.before_request
def load_logged_in_user():
    user_id = session.get('user_id')
    g.user = UserDetail.query.get(user_id) if user_id else None

@app.route('/')
def home():
    categories = GadgetCategory.query.all()
    return render_template('home.html', categories=categories)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if g.user:
        return redirect(url_for('home'))
    form = RegisterForm()
    form.role.choices = [(r.id, r.user_typename) for r in Role.query.all()]
    if request.method == 'POST' and form.validate_on_submit():
        if UserDetail.query.filter_by(u_email=form.email.data).first():
            flash('Email already registered.', 'danger')
        else:
            user = UserDetail(
                u_name=form.name.data,
                u_gender=form.gender.data,
                u_email=form.email.data,
                u_phone=form.phone.data,
                u_type=form.role.data,
                u_status=0,
            )
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            flash('Registration successful. Please login.', 'success')
            return redirect(url_for('login'))
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if g.user:
        return redirect(url_for('home'))
    form = LoginForm()
    if request.method == 'POST' and form.validate_on_submit():
        user = UserDetail.query.filter_by(u_email=form.email.data).first()
        if user and user.check_password(form.password.data):
            session.clear()
            session['user_id'] = user.id
            flash('Login successful.', 'success')
            return redirect(url_for('home'))
        flash('Invalid email or password.', 'danger')
    return render_template('login.html', form=form)

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('home'))

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if not g.user:
        flash('Please login to access your profile.', 'warning')
        return redirect(url_for('login'))
    form = ProfileForm()
    form.role.choices = [(r.id, r.user_typename) for r in Role.query.all()]
    if request.method == 'POST' and form.validate_on_submit():
        g.user.u_name = form.name.data
        g.user.u_email = form.email.data
        g.user.u_phone = form.phone.data
        g.user.u_gender = form.gender.data
        g.user.u_type = form.role.data
        db.session.commit()
        flash('Profile updated successfully.', 'success')
        return redirect(url_for('profile'))
    form.name.data = g.user.u_name
    form.email.data = g.user.u_email
    form.phone.data = g.user.u_phone
    form.gender.data = g.user.u_gender
    form.role.data = g.user.u_type
    return render_template('profile.html', form=form)

@app.route('/address', methods=['GET', 'POST'])
def address():
    if not g.user:
        flash('Please login to manage addresses.', 'warning')
        return redirect(url_for('login'))
    form = AddressForm()
    form.city_id.choices = [(c.id, f'{c.city_name}, {c.state.state_name}') for c in City.query.order_by(City.city_name).all()]
    addresses = g.user.addresses
    if request.method == 'POST' and form.validate_on_submit():
        address = UserAddress(
            u_id=g.user.id,
            buildingname=form.buildingname.data,
            street_name=form.street_name.data,
            city_id=form.city_id.data,
            pin_code=form.pin_code.data,
        )
        db.session.add(address)
        db.session.commit()
        flash('Address added successfully.', 'success')
        return redirect(url_for('address'))
    return render_template('address.html', form=form, addresses=addresses)

@app.route('/categories', methods=['GET', 'POST'])
def categories():
    if not g.user:
        flash('Please login to manage categories.', 'warning')
        return redirect(url_for('login'))
    form = CategoryForm()
    categories = GadgetCategory.query.order_by(GadgetCategory.category_added.desc()).all()
    if request.method == 'POST' and form.validate_on_submit():
        category = GadgetCategory(
            cat_name=form.cat_name.data,
            cat_description=form.cat_description.data,
        )
        db.session.add(category)
        db.session.commit()
        flash('Category added successfully.', 'success')
        return redirect(url_for('categories'))
    return render_template('categories.html', form=form, categories=categories)

@app.route('/feedback', methods=['GET', 'POST'])
def feedback():
    if not g.user:
        flash('Please login to send feedback.', 'warning')
        return redirect(url_for('login'))
    form = FeedbackForm()
    if request.method == 'POST' and form.validate_on_submit():
        feedback = FeedbackDetails(
            f_title=form.title.data,
            f_description=form.description.data,
            f_by=g.user.id,
        )
        db.session.add(feedback)
        db.session.commit()
        flash('Feedback sent successfully.', 'success')
        return redirect(url_for('home'))
    return render_template('feedback.html', form=form)

@app.route('/complaint', methods=['GET', 'POST'])
def complaint():
    if not g.user:
        flash('Please login to submit a complaint.', 'warning')
        return redirect(url_for('login'))
    form = ComplaintForm()
    if request.method == 'POST' and form.validate_on_submit():
        filename = None
        photo = request.files.get('photo')
        if photo and photo.filename and allowed_file(photo.filename):
            filename = secure_filename(photo.filename)
            photo.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        complaint = ComplainDetails(
            c_name=form.name.data,
            c_detail=form.detail.data,
            c_photo=filename,
            c_by=g.user.id,
        )
        db.session.add(complaint)
        db.session.commit()
        flash('Complaint submitted successfully.', 'success')
        return redirect(url_for('home'))
    return render_template('complaint.html', form=form)

@app.route('/dashboard')
def dashboard():
    if not g.user:
        flash('Please login to view the dashboard.', 'warning')
        return redirect(url_for('login'))
    users = UserDetail.query.order_by(UserDetail.u_name).all()
    feedbacks = FeedbackDetails.query.order_by(FeedbackDetails.f_on.desc()).all()
    complaints = ComplainDetails.query.order_by(ComplainDetails.c_on.desc()).all()
    return render_template('dashboard.html', users=users, feedbacks=feedbacks, complaints=complaints)

@app.cli.command('initdb')
def initdb():
    db.create_all()
    if not Role.query.first():
        roles = ['USER', 'BUYER', 'SELLER', 'RENT']
        for role_name in roles:
            db.session.add(Role(user_typename=role_name))
        db.session.commit()
    if not Country.query.first():
        country = Country(country_name='India')
        db.session.add(country)
        db.session.commit()
        state_names = {
            'Gujarat': ['Ahmedabad', 'Surat', 'Vadodara'],
            'Maharashtra': ['Mumbai', 'Pune', 'Nagpur'],
            'Karnataka': ['Bengaluru', 'Mysuru', 'Mangaluru'],
        }
        for state_name, cities in state_names.items():
            state = State(country_id=country.id, state_name=state_name)
            db.session.add(state)
            db.session.commit()
            for city_name in cities:
                db.session.add(City(state_id=state.id, city_name=city_name))
        db.session.commit()
    if not GadgetCategory.query.first():
        categories = [
            {'cat_name': 'Mobile', 'cat_description': 'Phones and accessories'},
            {'cat_name': 'Laptop', 'cat_description': 'Laptops and computers'},
            {'cat_name': 'TV', 'cat_description': 'Televisions and monitors'},
        ]
        for cat in categories:
            db.session.add(GadgetCategory(**cat))
        db.session.commit()
    print('Initialized the database.')

if __name__ == '__main__':
    app.run(debug=True)
