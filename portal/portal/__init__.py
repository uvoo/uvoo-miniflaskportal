import os
# import sys
# sys.path.append('../../')

import portal.utils
from portal import tests
tests.pre_start_tests()

from flask import Flask, current_app
# app = Flask(__name__)
# app = Flask(__name__, root_path='portal/')
# app = Flask(__name__, root_path='/app/portal')
app = Flask(__name__)
with app.app_context():
    # within this block, current_app points to app.
    print(current_app.name)
# app = Flask(__name__, root_path=os.path.join(os.getcwd(), 'portal'))
# app = Flask(__name__, root_path=os.path.join(os.getcwd(), 'portal'))


import portal.initapp
print("1===")
# import portal.cli
# import portal.views
from portal import views
print("2===")
import portal.models
print("3===")
import portal.unittests
print("4===")
