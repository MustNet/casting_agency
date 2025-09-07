# seed_db.py
from app import create_app
from models import db, Actor, Movie
from datetime import date

app = create_app()
with app.app_context():
    db.drop_all()
    db.create_all()

    a1 = Actor(name="Max Mustermann", age=35, gender="male")
    a2 = Actor(name="Anna Beispiel", age=28, gender="female")
    m1 = Movie(title="Test Movie", release_date=date(2024, 6, 1))
    m2 = Movie(title="Another Movie", release_date=date(2023, 12, 15))

    a1.insert()
    a2.insert()
    m1.insert()
    m2.insert()

    print("Seed finished: actors={}, movies={}".format(len(Actor.query.all()), len(Movie.query.all())))
