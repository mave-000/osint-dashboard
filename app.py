

from flask import Flask, render_template, request, jsonify, Response, stream_with_context
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests
import json

app = Flask(__name__)


# SHARED PLATFORM DATA
# Add new platforms here — both routes use this

PLATFORMS = {
    'GitHub':     'https://github.com/{username}',
    'Twitter':    'https://twitter.com/{username}',
    'Instagram':  'https://instagram.com/{username}',
    'TikTok':     'https://tiktok.com/@{username}',
    'Reddit':     'https://reddit.com/user/{username}',
    'Pinterest':  'https://pinterest.com/{username}',
    'Tumblr':     'https://{username}.tumblr.com',
    'Youtube':    'https://youtube.com/{username}',
    'Facebook':   'https://facebook.com/{username}',
    'Linkedin':   'https://linkedin.com/in/{username}',
    'Snapchat':   'https://snapchat.com/add/{username}',
    'Threads':    'https://threads.net/@{username}',
    'Gitlab':     'https://gitlab.com/{username}',
    'Behance':    'https://behance.net/{username}',
    'Dribbble':   'https://dribbble.com/{username}',
    'Medium':     'https://medium.com/@{username}',
    'Twitch':     'https://twitch.tv/{username}',
    'SoundCloud': 'https://soundcloud.com/{username}',
    'Spotify':    'https://open.spotify.com/user/{username}',
    'Patreon':    'https://patreon.com/{username}',
    'Vimeo':      'https://vimeo.com/{username}',
    'Flickr':     'https://flickr.com/people/{username}',
    'Linktree':   'https://linktr.ee/{username}',
    'Kick':       'https://kick.com/{username}',
    'Substack':   'https://{username}.substack.com',
    'DeviantArt': 'https://{username}.deviantart.com',
    'Goodreads':  'https://goodreads.com/{username}',
    'Roblox':     'https://roblox.com/{username}/profile',
    'Etsy':       'https://etsy.com/shop/{username}',
}

NOT_FOUND_INDICATORS = {
    'GitHub':     ['Not Found · GitHub'],
    'Twitter':    ["page doesn't exist", 'account suspended'],
    'Instagram':  ['page not found', 'content unavailable'],
    'TikTok':     ["couldn't find this account"],
    'Reddit':     ['page not found', 'sorry, nobody'],
    'Pinterest':  ['page not found', '404'],
    'Tumblr':     ["there's nothing here", 'not found'],
    'Youtube':    ['404', 'not found'],
    'Linkedin':   ['page not found'],
    'Twitch':     ["sorry. unless you've got a time machine"],
    'Medium':     ['page not found'],
    'Dribbble':   ['whoops, that page is gone'],
    'Substack':   ['no such substack'],
    'DeviantArt': ['not found'],
}

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}


# SHARED: Platform checker function. Used by both routes

def check_platform(platform, url):
    try:
        r = requests.get(url, timeout=5, allow_redirects=True, headers=HEADERS)

        if r.status_code == 404:
            found = False
        elif r.status_code == 200:
            indicators = NOT_FOUND_INDICATORS.get(platform, [])
            page_text = r.text.lower()
            found = not any(indicator.lower() in page_text for indicator in indicators)
        else:
            found = False

        return platform, {'url': url, 'found': found}

    except requests.exceptions.Timeout:
        return platform, {'url': url, 'found': False, 'error': 'Timeout'}

    except Exception:
        return platform, {'url': url, 'found': False, 'error': 'Failed'}



# ROUTE: Home Page

@app.route('/')
def index():
    return render_template('index.html')


# ROUTE: Email Search

@app.route('/search', methods=['POST'])
def search():
    data = request.get_json()
    query = data.get('query', '').strip()
    query_type = data.get('type', '')

    if not query:
        return jsonify({'error': 'No query provided'})

    if query_type == 'email':
        results = search_by_email(query)
    else:
        results = {'error': 'Invalid search type'}

    return jsonify(results)


# ROUTE: Streaming Username Search (SSE)

@app.route('/stream_username')
def stream_username():
    username = request.args.get('username', '').strip()

    if not username:
        return jsonify({'error': 'No username provided'})

    def generate():
        platforms = {k: v.replace('{username}', username) for k, v in PLATFORMS.items()}

        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = {
                executor.submit(check_platform, platform, url): platform
                for platform, url in platforms.items()
            }

            for future in as_completed(futures):
                platform, result = future.result()
                if result['found']:
                    yield f"data: {json.dumps({'platform': platform, 'url': result['url']})}\n\n"

        yield f"data: {json.dumps({'done': True})}\n\n"

    return Response(
        stream_with_context(generate()),
        mimetype='text/event-stream'
    )

# Email Search

def search_by_email(email):
    results = {}

    try:
        url = f"https://emailrep.io/{email}"
        # - If you get a 429 error, you'll need an API key | Get one at https://emailrep.io/ it's free for basic use
        headers = {"User-Agent": "osint-dashboard"}
        r = requests.get(url, headers=headers, timeout=10)

        if r.status_code == 200:
            data = r.json()
            results['reputation'] = data.get('reputation', 'unknown')
            results['suspicious'] = data.get('suspicious', False)
            results['breached'] = data.get('details', {}).get('breached', False)
            results['breach_count'] = data.get('details', {}).get('breach_count', 0)
            results['profiles'] = data.get('details', {}).get('profiles', [])
            results['domain'] = data.get('details', {}).get('domain_exists', False)
            results['deliverable'] = data.get('details', {}).get('deliverable', False)
        else:
            results['error'] = f"EmailRep returned status: {r.status_code}"

    except requests.exceptions.Timeout:
        results['error'] = 'Request timed out. Try again.'
    except requests.exceptions.ConnectionError:
        results['error'] = 'Connection failed. Check your internet.'
    except Exception as e:
        results['error'] = f'Unexpected error: {str(e)}'

    return results


if __name__ == '__main__':
    app.run(debug=True)