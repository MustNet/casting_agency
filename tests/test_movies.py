# tests/test_movies.py
import unittest
from app import create_app
from models import db, Movie
from unittest.mock import patch
from datetime import date

class MoviesTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app({'TESTING': True})
        self.client = self.app.test_client()
        with self.app.app_context():
            db.drop_all()
            db.create_all()
            m = Movie(title="Seed Movie", release_date=date(2022,1,1))
            m.insert()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_get_movies_success(self):
        fake_payload = {'permissions': ['get:movies']}
        with patch('auth.verify_decode_jwt', return_value=fake_payload):
            with patch('auth.check_permissions', return_value=True):
                res = self.client.get('/movies', headers={'Authorization': 'Bearer FAKE'})
                self.assertEqual(res.status_code, 200)
                data = res.get_json()
                self.assertTrue(data['success'])
                self.assertIsInstance(data['movies'], list)

    def test_post_movie_success(self):
        fake_payload = {'permissions': ['post:movies']}
        with patch('auth.verify_decode_jwt', return_value=fake_payload):
            with patch('auth.check_permissions', return_value=True):
                res = self.client.post('/movies', json={'title':'New','release_date':'2025-01-01'}, headers={'Authorization':'Bearer FAKE'})
                self.assertIn(res.status_code, (200,201))
                data = res.get_json()
                self.assertTrue(data['success'])

if __name__ == "__main__":
    unittest.main()
