from datetime import datetime

from flask import Flask, render_template, redirect, url_for, request, flash, session, abort
from flask_login import LoginManager, current_user, login_user, logout_user, login_required
from sqlalchemy.orm import joinedload

from database import db, get_model_fields, get_tables_name
from models import User, getModel, Tour, TourRecord

app = Flask(__name__, static_url_path='/static')
app.config['SECRET_KEY'] = '12345'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tour.db'
app.app_context().push()
db.init_app(app)

login = LoginManager(app)

@login.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

@app.route('/')
def index():
    users = db.session.query(User).all()
    data = []
    for user in users:
        item = dict()
        tours = user.tours
        item['user'] = user.name
        item['id'] = user.id
        item['tours'] = len(tours)
        data.append(item)
    print(data)
    return render_template('index.html', data=data)

@app.route('/tourist/<int:user_id>', methods=['GET', 'POST'])
def tourist(user_id):
    if request.method == 'POST':
        tour = Tour()
        try:
            tourdata = dict(request.form)
            tourdata['id_user'] = user_id
            tour.set_values(tourdata)
            db.session.add(tour)
            db.session.commit()
        except ValueError as e:
            flash(f'Введите правильные значения, {e}', category='danger')
        except KeyError as e:
            flash(f'Отсутсвуют данные, {e}', category='danger')

    user = db.session.query(User).filter_by(id=user_id).first()
    tours = user.tours
    return render_template('tourist.html', tours=tours, user=user, now=datetime.now(), owner=(current_user.id==user.id))

@app.route('/tourist/<int:id_user>/tour/<int:id_tour>', methods=['GET', 'POST'])
def records(id_user, id_tour):
    if request.method == 'POST':
        try:
            record = TourRecord()
            data = dict(request.form)
            data['tour_id'] = id_tour
            record.set_values(data)
            db.session.add(record)
            db.session.commit()
        except ValueError as e:
            flash(f'Введите правильные значения, {e}', category='danger')
        except KeyError as e:
            flash(f'Отсутсвуют данные, {e}', category='danger')
    user = db.session.query(User).filter_by(id=id_user).first()
    tour = db.session.query(Tour).filter_by(id=id_tour).first()
    tour_records = tour.records
    print(tour_records)
    return render_template('tour.html', user=user, tour=tour, tour_records=tour_records, owner=(current_user.id==user.id))


@app.route('/auth/register/', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index', username=current_user.name))
    if request.method == 'POST':
        form_name = request.form['name']
        form_email = request.form['email']
        form_password = request.form['password']
        if User.query.filter_by(email=form_email).first():
            flash('Такой пользователь уже существует')
        user = User()
        user.name = form_name
        user.email = form_email
        user.set_password(form_password)

        db.session.add(user)
        db.session.commit()
        return redirect(url_for('/auth/login'))
    return render_template('/auth/register.html')


@app.route('/auth/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        print("already auth")
        return redirect(url_for('index'))
    if request.method == 'POST':
        form_email = request.form['email']
        form_password = request.form['password']
        user = User.query.filter_by(email=form_email).first()
        if user and user.check_password(form_password):
            print("login accept")
            login_user(user)
            return redirect(url_for('index'))
        flash("Неверно введенные данные", 'danger')
    return render_template('/auth/login.html')


@app.route('/auth/logout')
@login_required
def logout():
    logout_user()
    return redirect('/auth/login')


@app.route('/admin')
@login_required
def admin():
    tables = get_tables_name()
    return render_template('/admin/main.html', tables=tables)


@app.route('/admin/tables/<name>', methods=['GET', 'POST'])
@login_required
def admin_tables(name):
    if request.method == 'POST':
        model = getModel(name)()
        model.set_values(request.form)
        db.session.add(model)
        db.session.commit()
    tables = get_tables_name()
    fields = get_model_fields(getModel(name))
    fkdict = dict()
    for field in fields:
        if field['foreign_key']:
            col = list(field['foreign_key'])[0].column
            res = db.session.query(col.table).all()
            fkdict[field['name']] = res
    fields_data = getModel(name).query.all()
    print(fields)
    return render_template('/admin/basicTable.html',
                           tables=tables,
                           tablename=name,
                           fields=fields,
                           data=fields_data,
                           fkdict=fkdict,
                           now=datetime.now())


if __name__ == '__main__':
    app.run(debug=True)
