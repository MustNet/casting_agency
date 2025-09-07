# tests/test_app.py
import os
import unittest
import json
from app import create_app
from models import db, Actor, Movie

class CastingAgencyTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app({'TESTING': True, 'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:'})
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()
            # seed one actor & movie
            actor = Actor(name='Alice', age=30, gender='female')
            movie = Movie(title='My Movie', release_date='2000-01-01')
            actor.insert()
            movie.insert()

    def tearDown(self):
        pass

    # Utility: monkeypatch requires_auth to bypass and provide permissions
    def _auth_header_for(self, permissions):
        # Instead of generating real JWTs, monkeypatch the requires_auth decorator in runtime.
        # In pytest you'd use monkeypatch. With unittest, we can patch the decorator function object.
        # For simplicity in this example, we'll assume endpoints accept test query param ?test_permissions=...
        return {'Authorization': 'Bearer TEST_TOKEN'}

    def test_get_actors_success(self):
        # simulate a token with get:actors permission by temporarily overriding auth.requires_auth
        from auth import requires_auth as real_requires_auth
        # a small wrapper to bypass
        def fake_requires_auth(permission=''):
            def decorator(f):
                def wrapper(*args, **kwargs):
                    # simulate payload containing permissions
                    payload = {'permissions': [permission]}
                    return f(payload, *args, **kwargs)
                wrapper.__name__ = f.__name__
                return wrapper
            return decorator
        import auth
        auth.requires_auth = fake_requires_auth

        res = self.client.get('/actors')
        data = json.loads(res.data)
        self.assertEqual(res.status_code, 200)
        self.assertTrue(data['success'])
        self.assertTrue(isinstance(data['actors'], list))

        # restore original
        auth.requires_auth = real_requires_auth

    def test_get_actors_unauthorized(self):
        # do not patch, so token missing -> 401
        res = self.client.get('/actors')
        self.assertEqual(res.status_code, 401)

    # Example RBAC tests for roles: check casting assistant cannot post actor
    def test_casting_assistant_cannot_post_actor(self):
        from auth import requires_auth as real_requires_auth
        def fake_requires_auth(permission=''):
            def decorator(f):
                def wrapper(*args, **kwargs):
                    # simulating assistant has only get:actors
                    payload = {'permissions': ['get:actors']}
                    # check permission will raise in auth.check_permissions -> produce 403 via AuthError
                    from auth import check_permissions
                    try:
                        check_permissions(permission, payload)
                    except Exception as ex:
                        raise ex
                    return f(payload, *args, **kwargs)
                wrapper.__name__ = f.__name__
                return wrapper
            return decorator
        import auth
        auth.requires_auth = fake_requires_auth

        res = self.client.post('/actors', json={'name': 'Bob', 'age': 25, 'gender': 'male'})
        self.assertIn(res.status_code, (403, 401))

        auth.requires_auth = real_requires_auth

    # Add more tests for Director/Producer permissions and for error cases (404 on delete non-existent)
    # ...

if __name__ == "__main__":
    unittest.main()
