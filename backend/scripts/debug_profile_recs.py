import json
import time
import urllib.request

BASE = 'http://127.0.0.1:8000'


def req(method, path, body=None):
    data = None if body is None else json.dumps(body).encode('utf-8')
    request = urllib.request.Request(
        BASE + path,
        data=data,
        headers={'Content-Type': 'application/json'},
        method=method,
    )
    with urllib.request.urlopen(request, timeout=30) as resp:
        raw = resp.read().decode('utf-8')
        return resp.status, json.loads(raw) if raw else {}


def main():
    email = f"debug.pref.{int(time.time())}@example.com"
    _, reg = req('POST', '/auth/register', {'email': email, 'password': 'Password123'})
    uid = reg['user_id']

    prefs = {
        'country': 'US',
        'ottServices': ['Netflix', 'Hulu', 'Prime Video'],
        'languages': ['English'],
        'genres': ['Drama', 'Romance'],
        'contentTypes': ['movie'],
        'psychometricAnswers': {
            'energy-level': 'steady',
            'emotional-vibe': 'calm',
            'pace-craving': 'slow',
        },
        'titleFeedback': [],
    }

    print('uid', uid)
    print('save_status', req('POST', '/users/profile', {'userId': uid, 'email': email, 'preferences': prefs})[0])
    profile = req('GET', f'/users/profile/{uid}')[1].get('data', {}).get('preferences', {})
    print('saved_profile', profile)

    status, recs = req('POST', '/recommendations', {'user_id': uid, 'limit': 5, 'exclude_previously_shown': False})
    print('rec_status', status, 'count', len(recs.get('recommendations', [])))
    for rec in recs.get('recommendations', [])[:5]:
        print(
            rec.get('title'),
            '| language=', rec.get('language'),
            '| platforms=', rec.get('platforms'),
        )


if __name__ == '__main__':
    main()
