import unittest
import os
from app import app, db, User
from werkzeug.security import generate_password_hash

class TestEditProfile(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test_edit.db'
        self.app = app.test_client()
        self.app_context = app.app_context()
        self.app_context.push()
        db.create_all()
        
        # Create a test user
        self.user = User(
            email='edit_test@example.com',
            password=generate_password_hash('password'),
            name='Original Name',
            profession='Original Profession'
        )
        db.session.add(self.user)
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
        if os.path.exists('test_edit.db'):
            os.remove('test_edit.db')

    def login(self, email, password):
        return self.app.post('/login', data=dict(
            email=email,
            password=password
        ), follow_redirects=True)

    def test_guest_ui_no_buttons(self):
        """Test that guests do NOT see login/register buttons in the header."""
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        content = response.data.decode('utf-8')
        
        with open('debug_edit.txt', 'w') as f:
            if 'style="padding: 5px 10px; font-size: 0.9rem;">Login</a>' in content:
                f.write("FAIL: Login button found in header\n")
                f.write(content[:1000])
            else:
                f.write("PASS: Login button not found in header\n")

        self.assertNotIn('style="padding: 5px 10px; font-size: 0.9rem;">Login</a>', content)

    def test_edit_profile(self):
        """Test that a user can edit their profile."""
        self.login('edit_test@example.com', 'password')
        
        try:
            # Get edit page
            response = self.app.get('/edit_profile')
            self.assertEqual(response.status_code, 200)
            
            # Post changes
            response = self.app.post('/edit_profile', data=dict(
                name='Updated Name',
                profession='Updated Profession',
                phone='9999999999',
                age='30'
            ), follow_redirects=True)
            
            self.assertEqual(response.status_code, 200)
            content = response.data.decode('utf-8')
            
            with open('debug_edit_profile.txt', 'w') as f:
                f.write(f"Response Status: {response.status_code}\n")
                if 'Profile updated successfully' not in content:
                    f.write("FAIL: Success message not found\n")
                    f.write(content[:1000])
                else:
                    f.write("PASS: Success message found\n")

            self.assertIn('Profile updated successfully', content)
            
            # Verify DB update
            # Reload user from DB
            user = User.query.filter_by(email='edit_test@example.com').first()
            self.assertEqual(user.name, 'Updated Name')
            self.assertEqual(user.profession, 'Updated Profession')
            self.assertEqual(user.phone, '9999999999')
            self.assertEqual(user.age, 30)
            
        except Exception as e:
            with open('debug_edit_error.txt', 'w') as f:
                f.write(f"ERROR: {str(e)}\n")
            raise e

if __name__ == '__main__':
    unittest.main()
