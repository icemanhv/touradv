from datetime import datetime

from flask_login import UserMixin
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from werkzeug.security import generate_password_hash, check_password_hash

from database import db

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    name = Column(String(255))
    email = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(128), nullable=False)
    is_admin = Column(Boolean, default=False)
    tours = relationship('Tour', back_populates="user")

    def __repr__(self):
        return f'{self.id, self.name, self.email, self.password_hash}'

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def set_values(self, form_data):
        self.name = form_data['name']
        self.email = form_data['email']
        self.password_hash = generate_password_hash(form_data['password_hash'])

class Tour(db.Model):
    __tablename__ = 'tours'
    id = Column(Integer, primary_key=True)
    title = Column(String(80), unique=False)
    desc = Column(Text, nullable=False)
    create = Column(DateTime(), default=datetime.now)
    finish = Column(DateTime(), default=datetime.now)
    id_user = Column(Integer, ForeignKey('users.id'))
    user = relationship('User', back_populates='tours')
    records = relationship('TourRecord', back_populates='tour')

    def set_values(self, form_data):
        self.title = form_data['title']
        self.desc = form_data['desc']
        self.create = datetime.strptime(form_data['create'], '%Y-%m-%dT%H:%M')
        self.finish = datetime.strptime(form_data['finish'], '%Y-%m-%dT%H:%M')
        self.id_user = int(form_data['id_user'])

    def __repr__(self):
        return f'{self.id, self.title, self.desc, self.create, self.finish, self.id_user}'

class TourRecord(db.Model):
    __tablename__ = 'tour_records'
    id = Column(Integer, primary_key=True)
    place = Column(Text, nullable=False)
    timestamp = Column(DateTime(), default=datetime.now)
    cost = Column(Integer, nullable=False)
    tour_id = Column(Integer, ForeignKey('tours.id'))
    tour = relationship('Tour', back_populates='records')

    def set_values(self, form_data):
        self.place = form_data['place']
        self.timestamp = datetime.strptime(form_data['timestamp'], '%Y-%m-%dT%H:%M')
        self.cost = form_data['cost']
        self.tour_id = form_data['tour_id']

    def __repr__(self):
        return f'{self.id, self.place, self.timestamp, self.cost, self.tour_id}'
def getModel(tablename):
    dictTables = { User.__tablename__ : User,
                   Tour.__tablename__ : Tour,
                   TourRecord.__tablename__ : TourRecord}
    return dictTables[tablename]

#Первоначальное создание базы данных и таблиц прямым вызовом файла
if __name__ == '__main__':
    from flask import Flask
    from database import db
    app = Flask(__name__, static_url_path='/static')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tour.db'
    app.app_context().push()
    db.init_app(app)
    db.create_all()
    admin = User()
    admin.is_admin = True
    admin.name = 'Администратор'
    admin.set_password('1234')
    admin.email = ''
    db.session.add(admin)
    db.session.commit()

