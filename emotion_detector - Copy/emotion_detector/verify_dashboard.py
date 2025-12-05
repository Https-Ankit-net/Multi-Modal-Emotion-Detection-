import unittest
from app import app, db, User, Prediction
from werkzeug.security import generate_password_hash

import os

class TestDashboardAccess(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test.db'
        self.app = app.test_client()
        self.app_context = app.app_context()
        self.app_context.push()
        db.create_all()
        
        # Create a test user
        self.user = User(
            email='dashboard_test@example.com',
            password=generate_password_hash('password'),
            name='Dashboard Tester',
            profession='Tester'
        )
        db.session.add(self.user)
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
        if os.path.exists('test.db'):
            os.remove('test.db')

    def login(self, email, password):
        return self.app.post('/login', data=dict(
            email=email,
            password=password
        ), follow_redirects=True)

    def test_guest_home_page(self):
        """Test that guests see the landing page, not the tools."""
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        content = response.data.decode('utf-8')
        if 'Unlock the Power of Emotion AI' not in content:
            print("DEBUG: Guest Home Page Content:\n", content[:500])
        self.assertIn('Unlock the Power of Emotion AI', content)
        self.assertIn('Login to Start', content)
        self.assertNotIn('Start Camera', content) # Tools should be hidden

    def test_guest_dashboard_access(self):
        """Test that guests are redirected to login when accessing dashboard."""
        response = self.app.get('/dashboard', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        content = response.data.decode('utf-8')
        if 'Login' not in content:
             print("DEBUG: Guest Dashboard Redirect Content:\n", content[:500])
        self.assertIn('Login', content) # Should be on login page

    def test_user_home_page(self):
        """Test that logged-in users see the tools."""
        self.login('dashboard_test@example.com', 'password')
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        content = response.data.decode('utf-8')
        if 'Start Camera' not in content:
            print("DEBUG: User Home Page Content:\n", content[:500])
        self.assertIn('Start Camera', content)
        self.assertNotIn('Unlock the Power of Emotion AI', content)

    def test_user_dashboard_access(self):
        """Test that logged-in users can access the dashboard."""
        self.login('dashboard_test@example.com', 'password')
        
        # Reload user to ensure we have the correct ID
        user = User.query.filter_by(email='dashboard_test@example.com').first()
        # Create a dummy prediction
        pred = Prediction(user_id=user.id, emotion='happy', prediction_type='face')
        db.session.add(pred)
        db.session.commit()
        
        response = self.app.get('/dashboard')
        self.assertEqual(response.status_code, 200)
        content = response.data.decode('utf-8')
        
        self.assertIn('User Dashboard', content)
        self.assertIn('Dashboard Tester', content)
        self.assertIn('Happy', content) # Prediction should be visible (Title case)

if __name__ == '__main__':
    unittest.main()
