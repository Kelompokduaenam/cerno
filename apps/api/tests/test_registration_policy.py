"""Only the deployment opt-in policy; no database or model evaluation."""
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from starlette.requests import Request

from app.auth import api
from app.config import Settings


@pytest.mark.parametrize('environment,opt_in,allowed', [
    ('production', False, False),
    ('production', True, True),
    ('development', False, True),
])
def test_registration_policy(monkeypatch, environment, opt_in, allowed):
    monkeypatch.setattr(api.settings, 'environment', environment)
    monkeypatch.setattr(api.settings, 'allow_unverified_registration', opt_in)
    monkeypatch.setattr(api, 'limit', lambda *_: None)
    calls = []

    def create(*args):
        calls.append(args)
        return SimpleNamespace(id='test', email='user@example.test', role='user')

    monkeypatch.setattr(api, 'create_user', create)
    request = Request({'type': 'http', 'method': 'POST', 'path': '/', 'headers': []})
    credentials = api.Credentials(email='user@example.test', password='Password123!')
    if allowed:
        assert api.register(credentials, request, None)['role'] == 'user'
        assert len(calls) == 1
    else:
        with pytest.raises(HTTPException) as error:
            api.register(credentials, request, None)
        assert error.value.status_code == 503
        assert not calls


def test_unverified_registration_default_is_closed():
    assert Settings(_env_file=None).allow_unverified_registration is False
