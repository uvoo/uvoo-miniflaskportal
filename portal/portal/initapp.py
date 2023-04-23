import yaml
from flask import current_app
from flask_cors import CORS
from os.path import isfile
from portal import app
import sys
# from werkzeug.contrib.fixers import ProxyFix
from werkzeug.middleware.proxy_fix import ProxyFix

# home_dir = str(Path.home())
# demoportal_config_file = f'{home_dir}/.democli.yaml'
portal_config_file = f'config.yaml'
if not isfile(portal_config_file):
    sys.exit(f'E: Portal config file {portal_config_file} does not exist.')
with open(portal_config_file, 'r') as stream:
    try:
        config = yaml.safe_load(stream)
    except Exception as e:
        raise SystemExit(f"E: config issue {portal_config_file} of {e}")

app.config = current_app.config  # get defaults
app.config.update(config)  # append our values
app.wsgi_app = ProxyFix(app.wsgi_app)
app.secret_key = 'dev'
CORS(app)
