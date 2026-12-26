"""Exercise the extracted server against an isolated, temporary SQLite database."""

import os
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

from flask import Flask


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.previous_directory = Path.cwd()
        cls.directory = tempfile.TemporaryDirectory()
        os.chdir(cls.directory.name)
        original = Path(__file__).resolve().with_name('original_main.pyc')
        with patch.object(Flask, 'run'):
            cls.namespace = runpy.run_path(str(original))
        cls.app = cls.namespace['app']
        cls.db = cls.namespace['db']
        cls.app.config['TESTING'] = True

    @classmethod
    def tearDownClass(cls):
        with cls.app.app_context():
            cls.db.session.remove()
            cls.db.engine.dispose()
        os.chdir(cls.previous_directory)
        cls.directory.cleanup()

    def setUp(self):
        with self.app.app_context():
            self.db.drop_all()
            self.db.create_all()
        self.client = self.app.test_client()

    def post(self, path, **body):
        return self.client.post(path, json=body)

    def login(self):
        self.assertEqual(self.post('/register', username='amina', password='abc').status_code, 200)
        response = self.post('/login', username='amina', password='abc')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['user_id'], 1)
        return response.json

    def test_authentication_errors(self):
        self.assertEqual(self.post('/register').status_code, 410)
        self.assertEqual(self.post('/register', username='amina').status_code, 410)
        self.assertEqual(self.post('/login', username='missing', password='abc').status_code, 403)
        self.login()
        self.assertEqual(self.post('/register', username='amina', password='abc').status_code, 402)
        self.assertEqual(self.post('/login', username='amina', password='wrong').status_code, 401)

    def test_tokens_in_json_and_refresh(self):
        tokens = self.login()
        self.assertEqual(self.post('/blogs').status_code, 401)
        self.assertEqual(self.post('/blogs', access_token='invalid').status_code, 422)
        refreshed = self.post('/refresh', refresh_token=tokens['refresh_token'])
        self.assertEqual(refreshed.status_code, 200)
        self.assertEqual(self.post('/blogs', access_token=refreshed.json['access_token']).json, {'blogs': []})
        self.assertEqual(self.post('/refresh', refresh_token=tokens['access_token']).status_code, 422)

    def test_blog_and_comment_lifecycle(self):
        token = self.login()['access_token']
        def request(path, **body):
            response = self.post(path, access_token=token, **body)
            self.assertEqual(response.status_code, 200, (path, response.get_data(as_text=True)))
            return response.json
        self.assertEqual(request('/add_blog', title='Первый пост', text='Текст'), {'message': 'ok'})
        blog = request('/blogs', shift=1, limit=10)['blogs'][0]
        self.assertEqual(blog, {'id': 1, 'title': 'Первый пост', 'text': 'Текст'})
        self.assertEqual(request('/get_blog', blog_id=1), blog)
        request('/edit_blog', blog_id=1, title='Новое название', text='Новый текст')
        self.assertEqual(request('/get_blog', blog_id=1)['text'], 'Новый текст')
        request('/add_message', blog_id=1, text='Привет!')
        message = request('/get_messages', blog_id=1, shift=1)['messages'][0]
        self.assertEqual(message, {'id': 1, 'text': 'Привет!', 'user_id': 1, 'username': 'amina'})
        request('/edit_message', message_id=1, text='Обновлено')
        self.assertEqual(request('/get_messages', blog_id=1)['messages'][0]['text'], 'Обновлено')
        request('/delete_message', message_id=1)
        self.assertEqual(request('/get_messages', blog_id=1), {'messages': []})
        request('/delete_blog', blog_id=1)
        self.assertEqual(request('/blogs'), {'blogs': []})

    def test_pagination_and_persistence(self):
        token = self.login()['access_token']
        for i in range(3):
            self.assertEqual(self.post('/add_blog', access_token=token, title=str(i), text='text').status_code, 200)
        response = self.post('/blogs', access_token=token, shift=2, limit=1)
        self.assertEqual(response.json['blogs'][0]['title'], '1')
        with self.app.app_context():
            self.db.session.remove()
            self.db.engine.dispose()
        self.assertEqual(len(self.post('/blogs', access_token=token).json['blogs']), 3)

    def test_original_errors(self):
        token = self.login()['access_token']
        response = self.post('/get_blog', access_token=token, blog_id=999)
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json, {'message': 'Wrong blod_id!'})
        self.assertEqual(self.post('/delete_message', access_token=token).status_code, 401)
        self.assertEqual(self.post('/add_blog', access_token=token, title=None, text=None).status_code, 401)

    def test_cors_and_methods(self):
        response = self.client.options('/blogs', headers={
            'Origin': 'http://localhost:5173',
            'Access-Control-Request-Method': 'POST',
            'Access-Control-Request-Headers': 'content-type',
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers['Access-Control-Allow-Origin'], 'http://localhost:5173')
        self.assertIn('POST', response.headers['Access-Control-Allow-Methods'])
        self.assertEqual(self.client.get('/blogs').status_code, 405)


if __name__ == '__main__':
    unittest.main(verbosity=2)
