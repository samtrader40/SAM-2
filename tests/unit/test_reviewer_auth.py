import unittest
from sam_runtime.reviewer_auth import AuthenticationError, _password_hash, _token_hash

class ReviewerAuthUnitTests(unittest.TestCase):
    def test_password_hash_is_salted_and_deterministic(self):
        salt=b"0123456789abcdef"
        self.assertEqual(_password_hash("correct horse battery staple",salt),
                         _password_hash("correct horse battery staple",salt))
        self.assertNotEqual(_password_hash("correct horse battery staple",salt),
                            _password_hash("different password",salt))
        self.assertNotEqual(_password_hash("correct horse battery staple",salt),
                            _password_hash("correct horse battery staple",b"fedcba9876543210"))

    def test_password_minimum_length(self):
        with self.assertRaises(AuthenticationError):
            _password_hash("short",b"0123456789abcdef")

    def test_session_token_is_stored_as_one_way_digest(self):
        token="a-long-random-session-token"
        self.assertEqual(_token_hash(token),_token_hash(token))
        self.assertNotEqual(_token_hash(token),token.encode())

if __name__=="__main__": unittest.main()
