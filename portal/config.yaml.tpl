# This is just an example right now. Will change to yaml in future.
# flask values are contained in config.py
prod: 
  authorized_domains: ['uvoo.io']
  default_domain: 'uvoo.io'
  ui_url: 'https://demoportal.uvoo.io'
  db_host: 'localhost'
  db_name: 'demoportal'
  db_user: 'demoportal'
  db_pass: 'demoportal1in'
DEBUG: DEBUG 
SQLALCHEMY_DATABASE_URI: {{ SQLALCHEMY_DATABASE_URI }}
DB_HOST: {{ DB_HOST }}
DB_NAME: {{ DB_NAME }}
DB_USER: {{ DB_USER }}
DB_PASS: {{ DB_PASS }}
# JWT_SECRET: { JWT_SECRET }
JWT_ALGORITHM: {{ JWT_ALGORITHM }}
REDIS_HOST: {{ REDIS_HOST }}
REDIS_NAME: {{ REDIS_NAME }}
REDIS_PASS: {{ REDIS_PASS }}
SQLALCHEMY_DATABASE_URI: {{ SQLALCHEMY_DATABASE_URI }}
JWT_ALGORITHM: {{ JWT_ALGORITHM }}

JWT_PRIVATE_KEY: |2
  {{ JWT_PRIVATE_KEY }}

JWT_PRIVATE_KEY: |2
  {{ JWT_PRIVATE_KEY }}

CLIENT_TOKEN: {{ CLIENT_TOKEN }}
SERVER_NAME: {{ SERVER_NAME }}

    # JWT_PUBLIC_KEY = open('jwt_ec_public_key', 'rb').read()
    # JWT_PUBLIC_KEY = open('jwt_ec_public_key', 'rb').read()
