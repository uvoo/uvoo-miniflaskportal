import portal.utils
from portal import tests
tests.pre_start_tests()

from flask import Flask

app = Flask(__name__)

import portal.initapp
import portal.views
import portal.models
import portal.unittests
