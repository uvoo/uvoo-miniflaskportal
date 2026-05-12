import base64
import datetime
import json
import jwt
import logging
import time
import uuid
import os
from io import BytesIO
from urllib.parse import urlparse

from flask import render_template, redirect, url_for, flash, session, \
    abort, send_from_directory, request, jsonify
from flask_bootstrap import Bootstrap5
from flask_login import login_required, login_user, logout_user, \
    current_user
from sqlalchemy.sql import text
from werkzeug.security import generate_password_hash

from portal import app
from portal.models import AccessToken, Api, db, License, User, UserApi, \
    Container, Key, ProvClient
import portal.utils as utils
from .forms import UserProfileForm

bootstrap = Bootstrap5(app)

DEMO_APIS = {
    1: {'name': 'app1', 'version': 'v0.1.0-demo', 'url': '/api/demo/app1'},
    2: {'name': 'app2', 'version': 'v0.1.0-demo', 'url': '/api/demo/app2'},
}


def flash_errors(form):
    for field, errors in form.errors.items():
        for error in errors:
            flash(u"Error in the %s field - %s" % (
                getattr(form, field).label.text,
                error
            ))


def safe_next_url(default='index'):
    next_url = request.args.get('next')
    if next_url and not urlparse(next_url).netloc and next_url.startswith('/'):
        return next_url
    return url_for(default)


@app.route('/healthz', methods=['GET'])
def healthz():
    return '0'


@app.route('/api/demo/<app_name>', methods=['GET'])
@login_required
def api_demo(app_name):
    demo_api = next(
        (item for item in DEMO_APIS.values() if item['name'] == app_name),
        None,
    )
    if demo_api is None:
        return jsonify(msg="Unknown demo API."), 404

    return jsonify({
        'ok': True,
        'service': demo_api['name'],
        'version': demo_api['version'],
        'user': current_user.username,
        'data': {
            'message': f"Hello from {demo_api['name']}.",
            'requests_today': 42,
            'latency_ms': 18,
        },
    })


@app.route('/api/get_node_urls', methods=['GET', 'POST'])
def get_service_urls():
    results = db.session.query(Api.name, Api.url).all()
    return jsonify([{'name': r.name, 'url': r.url} for r in results])


def create_jwt(user_id):
    user_apis = db.session.query(UserApi.api_id).filter_by(user_id=user_id).all()
    aud = [str(r.api_id) for r in user_apis]
    
    iss = 'https://portal.uvoo.io'
    sub = user_id
    iat = int(time.time())
    nbf = int(time.time())
    exp = int(time.time()) + 315360000  # expires in ~ 10 yrs
    jti = str(uuid.uuid1())
    
    jwt_payload = {'iss': iss,
                   'sub': sub,
                   'aud': aud,
                   'iat': iat,
                   'nbf': nbf,
                   'exp': exp,
                   'jti': jti}

    encoded_jwt = jwt.encode(
        jwt_payload,
        app.config['JWT_PRIVATE_KEY'],
        algorithm=app.config['JWT_ALGORITHM'])

    return {
        "access_token": encoded_jwt,
        "token_type": "bearer"
    }


def validate_jwt(jwt_bytes, request_uri=''):
    options = {
        'verify_signature': True,
        'verify_exp': True,
        'verify_nbf': True,
        'verify_iat': True,
        'verify_aud': False,
        'verify_iss': True,
        'require_exp': False,
        'require_iat': False,
        'require_nbf': False
    }
    audience = ['1', '2']
    try:
        r = jwt.decode(jwt_bytes,
                       app.config['JWT_PUBLIC_KEY'],
                       audience=audience,
                       algorithms=[app.config['JWT_ALGORITHM']],
                       options=options)
        
        user_id = r['sub']
        api_id = 1 if 'app1' in request_uri else (2 if 'app2' in request_uri else 0)
        
        cmd = text("UPDATE user_apis "
                   "SET monthly_requests = monthly_requests + 1 "
                   "WHERE user_id=:user_id AND api_id=:api_id")
        db.session.execute(cmd, {'user_id': user_id, 'api_id': api_id})
        db.session.commit()
        return 1, r
    except Exception as e:
        return 0, f"E: JWT verify failure! {repr(e)}"


@app.route('/api/auth_verify_show_info', methods=['GET', 'POST'])
def auth_verify_return_show_info():
    jwt_bearer = request.headers.get('Authorization')
    if not jwt_bearer:
        return jsonify(msg="Missing Authorization header"), 401
    jwt_bytes = jwt_bearer.split(" ")[1].encode('utf-8')
    r = validate_jwt(jwt_bytes)
    return jsonify({'msg': r[1]})


@app.route('/api/auth', methods=['GET', 'POST'])
def get_jwt():
    try:
        username = request.json['username']
        password = request.json['password']
    except Exception:
        return jsonify(msg="Invalid request."), 400
        
    user = User.query.filter_by(username=username).first()
    if user is None or not user.verify_password(password):
        return jsonify(msg="Invalid authentication."), 401
    
    return jsonify(create_jwt(user.id))


@app.route('/api/auth_verify', methods=['GET', 'POST'])
def jwt_verify():
    try:
        jwt_bearer = request.headers.get('Authorization')
        jwt_bytes = jwt_bearer.split(" ")[1].encode('utf-8')
        request_uri = request.headers.get('X-Original-URI', '')
        r = validate_jwt(jwt_bytes, request_uri)
        if r[0]:
            return jsonify({'msg': r[1]}), 200
        else:
            return jsonify({'msg': r[1]}), 401
    except Exception as e:
        return jsonify({'msg': str(e)}), 400


@app.route('/api/user_api_request_inc', methods=['GET', 'POST'])
def user_api_request_inc():
    try:
        client_token = request.json['client_token']
        if client_token != app.config['CLIENT_TOKEN']:
            return jsonify(msg="Invalid auth."), 401
        user_id = request.json['user_id']
        api_id = request.json['api_id']
    except Exception:
        return jsonify(msg="Invalid request."), 400
        
    try:
        cmd = text("UPDATE user_apis SET monthly_requests = monthly_requests + 1 "
                   "WHERE user_id=:user_id AND api_id=:api_id")
        db.session.execute(cmd, {'user_id': user_id, 'api_id': api_id})
        db.session.commit()
        return jsonify(msg="Success."), 200
    except Exception:
        return jsonify(msg="E: DB Commit fail."), 500


def log_msg(msg):
    log = logging.getLogger('portal')
    log.setLevel(logging.INFO)
    log.info(msg)


@app.route('/', methods=['GET', 'POST'])
def index():
    return render_template('index.html')


@app.route('/accesstokens', methods=['GET', 'POST'])
@login_required
def accesstokens():
    if request.method == 'POST':
        submit_button = request.form.get('submit_button')
        if submit_button == 'Add':
            access_token = utils.gen_random_string(32)
            if len(access_token) > 24:
                db.session.add(AccessToken(
                    user_id=current_user.id,
                    note="",
                    access_token=access_token))
                db.session.commit()
                flash(u'Token added.', 'success')
            else:
                flash(u'E: Add validation error.', 'error')
        elif submit_button == 'Update':
            l_access_token = request.form.get('l_access_token', '')
            if len(l_access_token) > 24:
                AccessToken.query.filter_by(
                    user_id=current_user.id,
                    id=request.form['l_id']).update(
                        dict(access_token=l_access_token,
                             note=request.form.get('l_note', '')))
                db.session.commit()
                flash(u'Token updated.', 'success')
            else:
                flash(u'E: Update validation error.', 'error')
        elif submit_button == 'Delete':
            AccessToken.query.filter_by(
                user_id=current_user.id,
                id=request.form['l_id']).delete()
            db.session.commit()
            flash(u'Token deleted.', 'success')
            
    r = AccessToken.query.filter_by(
        user_id=current_user.id).order_by(AccessToken.id).all()
    return render_template("accesstokens.html", accesstokens=r)


@app.route('/graphs', methods=['GET', 'POST'])
@login_required
def graphs():
    return render_template('graphs.html')


@app.route('/services', methods=['GET', 'POST'])
@login_required
def services():
    if request.method == 'POST':
        submit_button = request.form.get('submit_button')
        if submit_button == 'add_app1':
            add_demo_api_for_user(1)
        elif submit_button == 'add_app2':
            add_demo_api_for_user(2)

    result = (
        db.session.query(
            Api.name,
            Api.url,
            Api.version,
            UserApi.monthly_requests,
            UserApi.total_requests,
        )
        .join(UserApi, Api.id == UserApi.api_id)
        .filter(UserApi.user_id == current_user.id)
        .order_by(Api.id)
        .all()
    )
    return render_template('services.html', user_apis=result)


def add_demo_api_for_user(api_id):
    demo_api = DEMO_APIS[api_id]
    api = db.session.get(Api, api_id)
    if api is None:
        api = Api(id=api_id)
        db.session.add(api)
    api.name = demo_api['name']
    api.display_name = demo_api['name'].title()
    api.desc_text = 'Local demo JSON API'
    api.url = demo_api['url']
    api.version = demo_api['version']

    user_api = UserApi.query.filter_by(
        api_id=api_id,
        user_id=current_user.id,
    ).first()
    if user_api is None:
        db.session.add(UserApi(
            api_id=api_id,
            user_id=current_user.id,
            monthly_requests=0,
            total_requests=0,
        ))
        flash(f"{demo_api['name'].title()} added.", 'success')
    else:
        flash(f"{demo_api['name'].title()} already exists.", 'info')
    db.session.commit()


@app.route('/app1', methods=['GET', 'POST'])
@login_required
def ethereum():
    rdb = redis.Redis(host=app.config['REDIS_HOST'],
                      port=6379, db=app.config['REDIS_NAME'],
                      password=app.config['REDIS_PASS'])
    r = rdb.hget(current_user.username, 'app1_count')
    count = r.decode('utf-8') if r else '0'
    return render_template('app1.html', access_count=count)


@app.route('/fail')
@login_required
def fail():
    return render_template('fail.html')


@app.route('/favicon.png')
def favicon():
    return send_from_directory(os.path.join(app.root_path, 'static'),
                               'logo-uvooapp-1220x400.png', mimetype='image/png')


@app.route('/licenses', methods=['GET', 'POST'])
@login_required
def licenses():
    if request.method == 'POST':
        if request.form.get('submit_button') == 'add_license_demoapp1':
            subq = db.session.query(License.id).filter(License.user_id.is_(None)).limit(1).scalar_subquery()
            cmd = text("UPDATE licenses SET user_id=:user_id WHERE id = (:subq)")
            db.session.execute(cmd, {'user_id': current_user.id, 'subq': subq})
            db.session.commit()
            flash(u'DemoApp License Added.', 'success')

    r = License.query.filter_by(user_id=current_user.id).all()
    return render_template("licenses.html", licenses=r)


@app.route('/containers', methods=['GET', 'POST'])
@login_required
def containers():
    if request.method == 'POST':
        if request.form.get('submit_button') == 'create_demoapp1_container':
            sql = text("SELECT 'n-' || gen_random_uuid()")
            container_name = db.session.execute(sql).scalar()
            cmd = text("INSERT INTO container (name, user_id) VALUES (:name, :user_id)")
            db.session.execute(cmd, {'name': container_name, 'user_id': current_user.id})
            db.session.commit()
            flash(u'New container is being created.', 'success')

    r = Container.query.filter_by(user_id=current_user.id).all()
    return render_template("containers.html", containers=r)


@app.route('/container_ports', methods=['GET', 'POST'])
@login_required
def container_ports():
    if request.method == 'POST':
        if request.form.get('submit_button') == 'create_container_port_map':
            container_port = request.form.get('internal_port')
            container_name = request.form.get('container_name')
            
            q1 = db.session.query(text("id")).from_statement(text("SELECT id FROM container_port_map WHERE container_id IS NULL LIMIT 1")).scalar()
            q2 = db.session.query(text("id")).from_statement(text("SELECT id FROM container WHERE name=:name")).params(name=container_name).scalar()
            
            cmd = text("UPDATE container_port_map SET user_id=:user_id, container_id=:container_id, container_port=:port WHERE id=:id")
            db.session.execute(cmd, {'user_id': current_user.id, 'container_id': q2, 'port': container_port, 'id': q1})

            cmd_json = json.dumps({'container_name': container_name, 'container_type': 'lxd'})
            task_cmd = text("INSERT INTO task_queue (user_id, cmd, task_queue_client_id, completed) VALUES (:user_id, :cmd, 1, FALSE)")
            db.session.execute(task_cmd, {'user_id': current_user.id, 'cmd': cmd_json})
            db.session.commit()
            flash(u'New container port map is being created.', 'success')

    sql = text("""
        SELECT container.name, container_port_map.ipv4_address, transport_protocol, 
               container_port_map.proxy_port, container_port_map.container_port 
        FROM container, container_port_map 
        WHERE container.id = container_port_map.container_id AND container_port_map.user_id=:user_id
    """)
    r = db.session.execute(sql, {'user_id': current_user.id})
    return render_template("container_ports.html", container_ports=r)


def get_prov_client_id():
    access_token = request.args.get('access_token')
    client = ProvClient.query.filter_by(token=access_token).first()
    return client.id if client else None


@app.route('/prov/api/container', methods=['GET', 'POST'])
def api_provision():
    prov_client_id = get_prov_client_id()
    if not prov_client_id:
        return redirect(url_for('index'))

    if request.method == 'GET':
        action = request.args.get('action')
        if action == 'get_uncreated':
            sql = text("SELECT name, user_id FROM container WHERE created IS NULL")
            return jsonify([dict(r._mapping) for r in db.session.execute(sql)])
        if action == 'get_authorized_keys':
            sql = text("SELECT public_key FROM key WHERE add_to_authorized_keys = TRUE AND user_id = :user_id")
            return jsonify([dict(r._mapping) for r in db.session.execute(sql, {'user_id': request.args.get('user_id')})])
        if action == 'get_container_proxy_port_maps':
            sql = text("""
                SELECT container.name, transport_protocol, container_port_map.proxy_port, 
                       container_port_map.container_port, container_port_map.id as container_port_id 
                FROM container, container_port_map 
                WHERE container.id = container_port_map.container_id AND container_port_map.created IS NULL
            """)
            return jsonify([dict(r._mapping) for r in db.session.execute(sql)])

    if request.method == 'POST':
        action = request.args.get('action')
        if action == 'update_container_created':
            container_name = request.json['container_name']
            cmd = text("UPDATE container SET created = CURRENT_TIMESTAMP WHERE name = :name")
            db.session.execute(cmd, {'name': container_name})
            db.session.commit()
        if action == 'update_container_port_created':
            cmd = text("UPDATE container_port_map SET created = CURRENT_TIMESTAMP WHERE id = :id")
            db.session.execute(cmd, {'id': request.json['container_port_id']})
            db.session.commit()
        return jsonify(ok=True)

    return redirect(url_for('index'))


@app.route('/keys', methods=['GET', 'POST'])
@login_required
def keys():
    if request.method == 'POST':
        if request.form.get('submit_button') == 'create_ssh_key_pair':
            exists = Key.query.filter_by(user_id=current_user.id).first()
            if not exists:
                r = utils.create_key_pair()
                db.session.add(Key(
                    user_id=current_user.id,
                    private_key=r['private_key'],
                    public_key=r['public_key'],
                    key_cipher=r['key_cipher'],
                    key_format=r['key_format'],
                    add_to_authorized_keys=True
                ))
                db.session.commit()
                flash(u'Added public ssh key to available keys', 'success')
            else:
                flash(u'Currently limited to only one key.', 'error')

    rows = Key.query.filter_by(user_id=current_user.id).all()
    return render_template("keys.html", keys=rows)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(safe_next_url())
    if request.method == 'POST' and request.form.get('submit_button') == 'login':
        username = request.form.get("username")
        password = request.form.get("password")
        time_token = request.form.get("token")
        user = User.query.filter_by(username=username).first()
        if user is None or not user.verify_password(password):
            flash(u'Invalid username, password or token.', 'error')
            return redirect(url_for('login'))
        if user.otp_enabled:
            if not user.verify_totp(time_token):
                flash(u'Invalid token.', 'error')
                return redirect(url_for('login'))
        login_user(user)
        session.modified = True
        flash(u'You are now logged in!', 'success')
        return redirect(safe_next_url())
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))


@app.route('/reset', methods=['GET', 'POST'])
def reset():
    if request.method == 'GET':
        if 'reset_token' in request.args:
            reset_token = request.args['reset_token']
            cutoff = datetime.datetime.utcnow() - datetime.timedelta(hours=1)
            user = User.query.filter(
                User.reset_token == reset_token,
                User.reset_token_ts >= cutoff,
            ).first()

            if user is not None:
                return render_template('reset_pass.html')
            flash(u'Invalid or expired reset link.', 'error')
            return redirect(url_for('reset'))

    if request.method == 'POST':
        submit_button = request.form.get('submit_button')
        if submit_button == 'update_password':
            reset_token = request.args.get('reset_token')
            password = request.form.get('password', '')
            confirm_password = request.form.get('confirm_password', '')
            if password != confirm_password:
                flash(u'Passwords do not match.', 'error')
                return redirect(url_for('reset', reset_token=reset_token))
            cutoff = datetime.datetime.utcnow() - datetime.timedelta(hours=1)
            user = User.query.filter(
                User.reset_token == reset_token,
                User.reset_token_ts >= cutoff,
            ).first()
            if user is None:
                flash(u'Invalid or expired reset link.', 'error')
                return redirect(url_for('reset'))
            user.password = password
            user.reset_token = None
            user.reset_token_ts = None
            db.session.commit()
            flash(u'Password has been updated.', 'success')
            return redirect(url_for('login'))

        if submit_button == 'send_reset':
            email = request.form.get('email', '')
            if not utils.smtp_configured():
                flash('Password reset email is disabled until SMTP is configured.', 'info')
                return render_template('reset_request.html')

            user = User.query.filter(
                (User.username == email) |
                (User.email == email) |
                (User.recovery_email == email)
            ).first()
            if user is not None:
                reset_token = utils.gen_random_string(32)
                user.reset_token = reset_token
                user.reset_token_ts = datetime.datetime.utcnow()
                db.session.commit()

                reset_url = url_for('reset', reset_token=reset_token, _external=True)
                subject = 'Demo Portal Password Reset'
                body = f'Use {reset_url} to reset password. Link will be active for 1 hour.'
                if not utils.send_email(email, subject, body):
                    flash('Reset email could not be sent. Please try again later.', 'error')
                else:
                    flash('Reset link has been sent. Check email.', 'success')
            else:
                flash('If that account exists, a reset link has been sent.', 'info')
        else:
            flash(u'Invalid password reset request.', 'error')

    return render_template('reset_request.html')


@app.route('/reg_qrcode')
def reg_qrcode():
    if 'username' not in session:
        abort(404)
    user = User.query.filter_by(username=session['username']).first()
    if user is None:
        abort(404)

    del session['username']

    url = pyqrcode.create(user.get_totp_uri())
    stream = BytesIO()
    url.png(stream, scale=4, module_color=[0, 0, 0, 128],
            background=[0xff, 0xff, 0xcc])
    return stream.getvalue(), 200, {
        'Content-Type': 'image/png',
        'Cache-Control': 'no-cache, no-store, must-revalidate',
        'Pragma': 'no-cache',
        'Expires': '0'}


@login_required
@app.route('/qrcode')
def qrcode():
    user = User.query.filter_by(username=current_user.username).first()
    if user is None:
        return redirect(url_for('index'))

    url = pyqrcode.create(user.get_totp_uri())
    stream = BytesIO()
    url.png(stream, scale=4, module_color=[0, 0, 0, 128],
            background=[0xff, 0xff, 0xcc])
    return stream.getvalue(), 200, {
        'Content-Type': 'image/png',
        'Cache-Control': 'no-cache, no-store, must-revalidate',
        'Pragma': 'no-cache',
        'Expires': '0'}


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST' and request.form.get('submit_button') == 'register':
        username = request.form.get("username")
        password = request.form.get("password")
        user = User.query.filter_by(username=username).first()
        if user is not None:
            flash('Username already exists.', 'error')
            return redirect(url_for('register'))
        user = User(username=username, password=password, otp_enabled=False)
        db.session.add(user)
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('register.html')


@app.route('/static/<path:path>')
def send_js(path):
    return send_from_directory('static', path)


@app.route('/reg_two_factor_setup')
def reg_two_factor_setup():
    if 'username' not in session:
        return redirect(url_for('index'))
    user = User.query.filter_by(username=session['username']).first()
    if user is None:
        return redirect(url_for('index'))
    return render_template('reg_two_factor_setup.html'), 200, {
        'Cache-Control': 'no-cache, no-store, must-revalidate',
        'Pragma': 'no-cache',
        'Expires': '0'}


@login_required
@app.route('/twofactorauth', methods=['GET', 'POST'])
def twofactorauth():
    if request.method == 'POST' and request.form.get('submit_button') == 'update':
        random_str = os.getrandom(32, os.GRND_NONBLOCK)
        otp_secret = base64.b32encode(random_str).decode('utf-8')
        User.query.filter_by(username=current_user.username).update({'otp_secret': otp_secret})
        db.session.commit()
        flash(u'OTP secret been updated. Capture new QRCode with camera.', 'success')

    return render_template('twofactorauth.html'), 200, {
        'Cache-Control': 'no-cache, no-store, must-revalidate',
        'Pragma': 'no-cache',
        'Expires': '0'}


@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    user = User.query.filter_by(id=current_user.id).first()
    form = UserProfileForm(obj=user)
    if request.method == 'POST' and form.validate():
        user.username = form.username.data
        user.recovery_email = form.recovery_email.data
        user.phone = form.phone.data
        user.otp_enabled = form.otp_enabled.data
        db.session.commit()
        flash(u'User profile info updated.', 'success')
        return redirect(url_for('profile'))
    return render_template('profile.html', form=form)
