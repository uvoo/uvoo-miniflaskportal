from os.path import isfile
from portal import app
import sys
from werkzeug.middleware.proxy_fix import ProxyFix
import yaml
from flask_cors import CORS

portal_config_file = 'config.yaml'
if not isfile(portal_config_file):
    sys.exit(f'E: Portal config file {portal_config_file} does not exist.')

with open(portal_config_file, 'r') as stream:
    try:
        config = yaml.safe_load(stream)
    except Exception as e:
        raise SystemExit(f"E: config issue {portal_config_file} of {e}")

app.config.update(config)
app.wsgi_app = ProxyFix(app.wsgi_app)
app.secret_key = app.config.get('SECRET_KEY')
CORS(app)


@app.after_request
def add_cache_headers(response):
    if (response.content_type or '').startswith('text/html'):
        response.headers['Cache-Control'] = (
            'no-store, no-cache, must-revalidate, max-age=0, private'
        )
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
    return response
