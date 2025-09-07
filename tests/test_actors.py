# tests/test_actors.py
import unittest
from app import create_app
from models import db, Actor
from unittest.mock import patch

class ActorsTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app({'TESTING': True})
        self.client = self.app.test_client()
        with self.app.app_context():
            db.drop_all()
            db.create_all()
            # seed one actor
            a = Actor(name="Seed", age=30, gender="male")
            a.insert()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_get_actors_success(self):
        fake_payload = {'permissions': ['get:actors']}
        with patch('auth.verify_decode_jwt', return_value=fake_payload):
            with patch('auth.check_permissions', return_value=True):
                res = self.client.get('/actors', headers={'Authorization': 'Bearer FAKE'})
                self.assertEqual(res.status_code, 200)
                data = res.get_json()
                self.assertTrue(data['success'])
                self.assertIsInstance(data['actors'], list)

    def test_post_actor_forbidden_for_assistant(self):
        # assistant has only get:actors
        fake_payload = {'permissions': ['get:actors']}
        with patch('auth.verify_decode_jwt', return_value=fake_payload):
            with patch('auth.check_permissions', side_effect=Exception('forbidden')):
                res = self.client.post('/actors', json={'name':'A','age':20,'gender':'f'}, headers={'Authorization':'Bearer FAKE'})
                # Expect 401/403 depending on your error handling; we check non-200
                self.assertNotEqual(res.status_code, 200)

    def test_post_actor_success_director(self):
        fake_payload = {'permissions': ['post:actors']}
        with patch('auth.verify_decode_jwt', return_value=fake_payload):
            with patch('auth.check_permissions', return_value=True):
                res = self.client.post('/actors', json={'name':'B','age':22,'gender':'f'}, headers={'Authorization':'Bearer FAKE'})
                self.assertIn(res.status_code, (200,201))
                data = res.get_json()
                self.assertTrue(data['success'])

if __name__ == "__main__":
    unittest.main()
