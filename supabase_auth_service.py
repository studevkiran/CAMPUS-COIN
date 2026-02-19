import os

from supabase import create_client


class SupabaseAuthService:
    def __init__(self):
        self.url = os.environ.get('SUPABASE_URL')
        self.anon_key = os.environ.get('SUPABASE_ANON_KEY')
        self.enabled = bool(self.url and self.anon_key)
        self.client = create_client(self.url, self.anon_key) if self.enabled else None

    def sign_up_email(self, email, password, metadata=None):
        if not self.enabled:
            return {'success': False, 'error': 'Supabase Auth is not configured'}

        try:
            payload = {
                'email': email,
                'password': password,
            }
            if metadata:
                payload['options'] = {'data': metadata}

            result = self.client.auth.sign_up(payload)
            user_obj = getattr(result, 'user', None)
            return {
                'success': True,
                'user_id': getattr(user_obj, 'id', None),
                'result': result,
            }
        except Exception as exc:
            return {'success': False, 'error': str(exc)}

    def sign_in_email(self, email, password):
        if not self.enabled:
            return {'success': False, 'error': 'Supabase Auth is not configured'}

        try:
            result = self.client.auth.sign_in_with_password({
                'email': email,
                'password': password,
            })
            user_obj = getattr(result, 'user', None)
            return {
                'success': True,
                'user_id': getattr(user_obj, 'id', None),
                'result': result,
            }
        except Exception as exc:
            return {'success': False, 'error': str(exc)}
