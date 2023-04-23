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

# app.config = config
# current_app.config = config
app.config = current_app.config
app.config.update(config)

# json.loads
# print(app.config)
# app.config.update(config)
# app.config
# sys.exit()
# {'root_path': '/mnt/c/Users/busk/src/portal-demo/portal/portal'}
# app.app_context()
# print(app.config['DB_HOST']);
# app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite://test.db"
# sys.exit()

app.wsgi_app = ProxyFix(app.wsgi_app)
app.secret_key = 'dev'
# app.config.from_object('config.ProductionConfig')
# app.config.from_object('config.DevelopmentConfig')
# app.config.from_object('/mnt/c/Users/busk/src/portal-demo/portal/config.DevelopmentConfig')

# leaving for ref for immediate future
# app.config.from_object('yourapplication.default_settings')
# app.config.from_envvar('YOURAPPLICATION_SETTINGS')

CORS(app)
