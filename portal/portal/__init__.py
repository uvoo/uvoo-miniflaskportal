from flask import Flask

app = Flask(__name__)

# Import modules to register them with the app
import portal.initapp
import portal.views
import portal.models
