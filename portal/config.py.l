import os
from dotenv import dotenv_values

config = {
    **dotenv_values(".env"),  # load shared development variables
    **os.environ,  # override loaded values with environment variables
}

basedir = os.path.abspath(os.path.dirname(__file__))


class Config(object):
    DEBUG = False
    TESTING = False
    #SQLALCHEMY_DATABASE_URI = 'postgresql://demoportal:demoportal1in@127.0.0.1/demoportal'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_SECRET_KEY = 'G183823542123618556618846012318562447050'
    # SERVER_NAME="0.0.0.0:5001"
    # SERVER_NAME="0.0.0.0"
    # FLASK_RUN_PORT=5001


class ProductionConfig(Config):
    DB_HOST = config['POSTGRES_HOST']
    DB_NAME = config['POSTGRES_DB']
    DB_USER = config['POSTGRES_USER']
    DB_PASS = config['POSTGRES_PASSWORD']
    JWT_SECRET = config['JWT_SECRET'] 
    JWT_ALGORITHM = config['JWT_ALGORITHM'] 
    REDIS_HOST = config['REDIS_HOST']
    REDIS_NAME = config['REDIS_NAME']
    REDIS_PASS = config['REDIS_PASS']
    SQLALCHEMY_DATABASE_URI = config['SQLALCHEMY_DATABASE_URI'] 
    JWT_ALGORITHM = config['JWT_ALGORITHM'] 
    JWT_PRIVATE_KEY = config['JWT_PRIVATE_KEY'] 
    JWT_PUBLIC_KEY = config['JWT_PUBLIC_KEY'] 
    # JWT_PRIVATE_KEY = open('jwt_ec_private_key', 'rb').read()
    # JWT_PUBLIC_KEY = open('jwt_ec_public_key', 'rb').read()
    # JWT_ALGORITHM = "RS512"
    # JWT_PRIVATE_KEY = open('jwt_rsa_private_key', 'rb').read()
    # JWT_PUBLIC_KEY = open('jwt_rsa_public_key', 'rb').read()
    CLIENT_TOKEN = config['CLIENT_TOKEN'] 


class DevelopmentConfig(Config):
    DEBUG = config['DEBUG'] 
    #SQLALCHEMY_DATABASE_URI = 'sqlite:////tmp/portal.db'
   # SQLALCHEMY_DATABASE_URI = 'sqlite:////demoportal.db'
    #app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'app.sqlite')
    # SQLALCHEMY_DATABASE_URI = 'postgresql://demoportal:demoportal@demoflaskpgsqlnginxdocker_db_1/demoportal'
    SQLALCHEMY_DATABASE_URI = config['SQLALCHEMY_DATABASE_URI'] 
    # DB_HOST = 'demoflaskpgsqlnginxdocker_db_1'
    DB_HOST = config['DB_HOST'] 
    DB_NAME = config['DB_NAME'] 
    DB_USER = config['DB_USER'] 
    DB_PASS = config['DB_PASS'] 
    JWT_SECRET = config['JWT_SECRET'] 
    JWT_ALGORITHM = config['JWT_ALGORITHM'] 
    REDIS_HOST = config['REDIS_HOST'] 
    REDIS_NAME = config['REDIS_NAME'] 
    REDIS_PASS = config['REDIS_PASS'] 
    SQLALCHEMY_DATABASE_URI = config['SQLALCHEMY_DATABASE_URI'] 
    JWT_ALGORITHM = config['JWT_ALGORITHM'] 
    JWT_PRIVATE_KEY = config['JWT_PRIVATE_KEY'] 
    JWT_PRIVATE_KEY = config['JWT_PRIVATE_KEY']
    # JWT_PUBLIC_KEY = open('jwt_ec_public_key', 'rb').read()
    # JWT_PUBLIC_KEY = open('jwt_ec_public_key', 'rb').read()
    CLIENT_TOKEN = config['CLIENT_TOKEN'] 


class TestingConfig(Config):
    TESTING = config['TESTING'] 
