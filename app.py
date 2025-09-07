# app.py
import os
from flask import Flask, request, jsonify, abort, g
from models import db, Movie, Actor
import auth  # importiere das auth-modul, nutzen wir zur Laufzeit
from datetime import datetime
from flask_cors import CORS
from dotenv import load_dotenv
load_dotenv()   # lädt .env in os.environ


def _run_auth_check(permission):
    """
    Führt die Auth-Überprüfung zur Laufzeit aus, indem der aktuell (evtl. gemockte)
    requires_auth-Decorator ausgeführt wird. Wenn die Prüfung scheitert, wird
    eine AuthError geworfen und von Flask behandelt.
    """
    # requires_auth(permission) gibt einen Decorator zurück; wenden wir auf eine Dummy-Funktion an
    dec = getattr(auth, "requires_auth")
    dummy = lambda *a, **k: None
    wrapped = dec(permission)(dummy)
    return wrapped()  # ruft die Prüfung auf; bei Erfolg -> None, bei Fehler -> Exception

def create_app(test_config=None):
    app = Flask(__name__)
    CORS(app, resources={r"/*": {"origins": ["http://localhost:5173", "http://127.0.0.1:5173"]}},
         supports_credentials=True,
         allow_headers=["Content-Type", "Authorization"])
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv('DATABASE_URL', 'sqlite:///casting.db')
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    with app.app_context():
        db.create_all()

    # GET all actors
    @app.route('/actors')
    def get_actors():
        _run_auth_check('get:actors')
        actors = [a.format() for a in Actor.query.all()]
        return jsonify({
            "success": True,
            "actors": actors
        }), 200

    # GET all movies
    @app.route('/movies', methods=['GET'])
    def get_movies():
        _run_auth_check('get:movies')
        movies = Movie.query.all()
        return jsonify({
            'success': True,
            'movies': [m.format() for m in movies]
        }), 200

    # POST actor
    @app.route('/actors', methods=['POST'])
    def create_actor():
        _run_auth_check('post:actors')
        data = request.get_json() or {}
        if not data or 'name' not in data or 'age' not in data or 'gender' not in data:
            abort(400)
        actor = Actor(name=data['name'], age=data['age'], gender=data['gender'])
        actor.insert()
        return jsonify({'success': True, 'actor': actor.format()}), 201

    # POST movie
    @app.route('/movies', methods=['POST'])
    def create_movie():
        _run_auth_check('post:movies')
        data = request.get_json() or {}
        if not data or 'title' not in data or 'release_date' not in data:
            abort(400)
        try:
            release_date = datetime.fromisoformat(data['release_date']).date()
        except Exception:
            abort(400)
        movie = Movie(title=data['title'], release_date=release_date)
        movie.insert()
        return jsonify({'success': True, 'movie': movie.format()}), 201

    # PATCH actor
    @app.route('/actors/<int:actor_id>', methods=['PATCH'])
    def patch_actor(actor_id):
        _run_auth_check('patch:actors')
        actor = Actor.query.get(actor_id)
        if not actor:
            abort(404)
        data = request.get_json() or {}
        if 'name' in data:
            actor.name = data['name']
        if 'age' in data:
            actor.age = data['age']
        if 'gender' in data:
            actor.gender = data['gender']
        actor.update()
        return jsonify({'success': True, 'actor': actor.format()}), 200

    # PATCH movie
    @app.route('/movies/<int:movie_id>', methods=['PATCH'])
    def patch_movie(movie_id):
        _run_auth_check('patch:movies')
        movie = Movie.query.get(movie_id)
        if not movie:
            abort(404)
        data = request.get_json() or {}
        if 'title' in data:
            movie.title = data['title']
        if 'release_date' in data:
            try:
                movie.release_date = datetime.fromisoformat(data['release_date']).date()
            except Exception:
                abort(400)
        movie.update()
        return jsonify({'success': True, 'movie': movie.format()}), 200

    # DELETE actor
    @app.route('/actors/<int:actor_id>', methods=['DELETE'])
    def delete_actor(actor_id):
        _run_auth_check('delete:actors')
        actor = Actor.query.get(actor_id)
        if not actor:
            abort(404)
        actor.delete()
        return jsonify({'success': True, 'delete': actor_id}), 200

    # DELETE movie
    @app.route('/movies/<int:movie_id>', methods=['DELETE'])
    def delete_movie(movie_id):
        _run_auth_check('delete:movies')
        movie = Movie.query.get(movie_id)
        if not movie:
            abort(404)
        movie.delete()
        return jsonify({'success': True, 'delete': movie_id}), 200

    # Error handlers (mindestens 4)
    @app.errorhandler(auth.AuthError)
    def handle_auth_error(ex):
        err = ex.error if isinstance(ex.error, dict) else {'message': str(ex.error)}
        status = ex.status_code if hasattr(ex, 'status_code') else 401
        return jsonify({'success': False, 'error': status, 'message': err}), status

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({'success': False, 'error': 400, 'message': 'bad request'}), 400

    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({'success': False, 'error': 401, 'message': 'unauthorized'}), 401

    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({'success': False, 'error': 403, 'message': 'forbidden'}), 403

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'success': False, 'error': 404, 'message': 'resource not found'}), 404

    @app.errorhandler(422)
    def unprocessable(error):
        return jsonify({'success': False, 'error': 422, 'message': 'unprocessable'}), 422

    @app.errorhandler(500)
    def server_error(error):
        return jsonify({'success': False, 'error': 500, 'message': 'internal server error'}), 500

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
