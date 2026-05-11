DEBUG: {{ FLASK_DEBUG | default(false) }}
SECRET_KEY: {{ SECRET_KEY | default("dev-only-change-me") }}
SQLALCHEMY_DATABASE_URI: {{ SQLALCHEMY_DATABASE_URI }}
SQLALCHEMY_TRACK_MODIFICATIONS: false
DB_HOST: {{ DB_HOST }}
DB_NAME: {{ DB_NAME }}
DB_USER: {{ DB_USER }}
DB_PASS: {{ DB_PASS }}
JWT_ALGORITHM: {{ JWT_ALGORITHM | default("HS256") }}
REDIS_HOST: {{ REDIS_HOST | default("redis") }}
REDIS_NAME: {{ REDIS_NAME | default(0) }}
REDIS_PASS: {{ REDIS_PASS | default("") }}

JWT_PRIVATE_KEY: |

  {{ JWT_PRIVATE_KEY | indent(2) }}

JWT_PUBLIC_KEY: |

  {{ JWT_PUBLIC_KEY | indent(2) }}

CLIENT_TOKEN: {{ CLIENT_TOKEN }}
