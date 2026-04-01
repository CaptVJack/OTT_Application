import json
import time
import urllib.request
import urllib.error

BASE = 'http://127.0.0.1:8000'


def req(method, path, body=None, headers=None):
    hdr = {'Content-Type': 'application/json'}
    if headers:
        hdr.update(headers)
    data = None if body is None else json.dumps(body).encode('utf-8')
    request = urllib.request.Request(BASE + path, data=data, headers=hdr, method=method)
    try:
        with urllib.request.urlopen(request, timeout=30) as resp:
            raw = resp.read().decode('utf-8')
            return resp.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as err:
        raw = err.read().decode('utf-8')
        try:
            payload = json.loads(raw) if raw else {}
        except Exception:
            payload = {'raw': raw}
        return err.code, payload


def normalize_list(value):
    if not value:
        return []
    if isinstance(value, list):
        return [str(v).strip().lower() for v in value if str(v).strip()]
    return [str(value).strip().lower()]


def extract_platform_names(item):
    out = []
    platforms = item.get('platforms') or item.get('available_on') or item.get('streamingPlatforms') or []
    if isinstance(platforms, list):
        for p in platforms:
            if isinstance(p, str):
                out.append(p.strip().lower())
            elif isinstance(p, dict):
                name = p.get('name')
                if name:
                    out.append(str(name).strip().lower())
    return out


def scenario_payload(country, ott, languages, genres, content_types, psycho):
    return {
        'country': country,
        'ottServices': ott,
        'languages': languages,
        'genres': genres,
        'contentTypes': content_types,
        'psychometricAnswers': psycho,
        'titleFeedback': [],
    }


def run():
    scenarios = [
        {
            'name': 'India Tamil Action',
            'prefs': scenario_payload(
                'IN',
                ['Netflix', 'Prime Video', 'Disney+ Hotstar'],
                ['Tamil'],
                ['Action', 'Thriller', 'Drama'],
                ['movie', 'series'],
                {'energy-level': 'high', 'emotional-vibe': 'thrilled', 'pace-craving': 'snappy'}
            )
        },
        {
            'name': 'US English Drama',
            'prefs': scenario_payload(
                'US',
                ['Netflix', 'Hulu', 'Prime Video'],
                ['English'],
                ['Drama', 'Romance'],
                ['movie'],
                {'energy-level': 'steady', 'emotional-vibe': 'calm', 'pace-craving': 'slow'}
            )
        },
        {
            'name': 'Korea Thriller Focus',
            'prefs': scenario_payload(
                'KR',
                ['Netflix'],
                ['Korean'],
                ['Thriller', 'Mystery'],
                ['movie', 'series'],
                {'energy-level': 'medium', 'emotional-vibe': 'intense', 'pace-craving': 'fast'}
            )
        },
        {
            'name': 'Hindi Family Mix',
            'prefs': scenario_payload(
                'IN',
                ['Netflix', 'JioCinema', 'Zee5'],
                ['Hindi'],
                ['Family', 'Comedy'],
                ['movie'],
                {'energy-level': 'low', 'emotional-vibe': 'joyful', 'pace-craving': 'gentle'}
            )
        },
    ]

    print('--- Multi-Preference Recommendation Validation ---')
    all_pass = True

    for idx, sc in enumerate(scenarios, 1):
        email = f"qa.pref{idx}.{int(time.time())}@example.com"
        password = 'Password123'

        s, reg = req('POST', '/auth/register', {'email': email, 'password': password, 'display_name': sc['name']})
        uid = reg.get('user_id')
        if s != 200 or not uid:
            print(f"[{idx}] {sc['name']} -> FAIL register status={s}")
            all_pass = False
            continue

        s, _ = req('POST', '/users/profile', {'userId': uid, 'email': email, 'preferences': sc['prefs']})
        if s != 200:
            print(f"[{idx}] {sc['name']} -> FAIL profile save status={s}")
            all_pass = False
            continue

        s, recs = req('POST', '/recommendations', {'user_id': uid, 'limit': 10, 'exclude_previously_shown': False})
        items = recs.get('recommendations', [])
        if s != 200 or len(items) == 0:
            print(f"[{idx}] {sc['name']} -> FAIL recommendations status={s} count={len(items)}")
            all_pass = False
            continue

        pref_lang = normalize_list(sc['prefs']['languages'])
        pref_genres = set(normalize_list(sc['prefs']['genres']))
        pref_ott = set(normalize_list(sc['prefs']['ottServices']))

        lang_hits = 0
        genre_hits = 0
        platform_hits = 0
        sample = []

        for item in items:
            item_lang = str(item.get('language') or '').strip().lower()
            item_genres = set(normalize_list(item.get('genres') or item.get('genreList')))
            item_platforms = set(extract_platform_names(item))

            if item_lang in pref_lang:
                lang_hits += 1
            if item_genres.intersection(pref_genres):
                genre_hits += 1
            if item_platforms.intersection(pref_ott):
                platform_hits += 1

            sample.append((item.get('title', '?'), item.get('language', '?')))

        total = len(items)
        lang_ratio = lang_hits / total
        genre_ratio = genre_hits / total
        platform_ratio = platform_hits / total

        # Pragmatic thresholds for heterogeneous catalog metadata.
        scenario_pass = (
            total >= 5 and
            genre_ratio >= 0.5 and
            (lang_ratio >= 0.2 or pref_lang == ['english']) and
            platform_ratio >= 0.2
        )
        all_pass = all_pass and scenario_pass

        print(f"[{idx}] {sc['name']}")
        print(
            f"    count={total} "
            f"lang_match={lang_hits}/{total} ({lang_ratio:.0%}) "
            f"genre_match={genre_hits}/{total} ({genre_ratio:.0%}) "
            f"platform_match={platform_hits}/{total} ({platform_ratio:.0%})"
        )
        print(f"    sample_top3={[f'{t} ({l})' for t, l in sample[:3]]}")
        print(f"    verdict={'PASS' if scenario_pass else 'WARN'}")

    print('overall_verdict=', 'PASS' if all_pass else 'WARN')
    print('--- End Validation ---')


if __name__ == '__main__':
    run()
