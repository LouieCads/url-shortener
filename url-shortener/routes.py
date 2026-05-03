import random
import string

from flask import Blueprint, request, jsonify, redirect

from models import create_url, get_url_by_short_code, increment_click_count

bp = Blueprint('routes', __name__)


def generate_short_code(length=6):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choices(chars, k=length))


@bp.route('/shorten', methods=['POST'])
def shorten():
    data = request.get_json(silent=True)
    if not data or 'url' not in data:
        return jsonify({'error': 'URL is required'}), 400

    url = data['url']
    if not isinstance(url, str) or not (url.startswith('http://') or url.startswith('https://')):
        return jsonify({'error': 'URL must start with http:// or https://'}), 400

    short_code = generate_short_code()
    while get_url_by_short_code(short_code):
        short_code = generate_short_code()

    create_url(url, short_code)

    return jsonify({
        'short_code': short_code,
        'short_url': f'http://localhost:5000/{short_code}'
    }), 201


@bp.route('/<short_code>', methods=['GET'])
def redirect_url(short_code):
    entry = get_url_by_short_code(short_code)
    if not entry:
        return jsonify({'error': 'Short code not found'}), 404

    increment_click_count(short_code)
    return redirect(entry['original_url'], code=302)


@bp.route('/stats/<short_code>', methods=['GET'])
def get_stats(short_code):
    entry = get_url_by_short_code(short_code)
    if not entry:
        return jsonify({'error': 'Short code not found'}), 404

    return jsonify({
        'original_url': entry['original_url'],
        'short_code':   entry['short_code'],
        'clicks':       entry['click_count'],
        'created_at':   entry['created_at']
    })
