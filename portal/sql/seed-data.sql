-- This is assuming fresh db - user insert to users has id=1.
-- user:pass for testing is portaltester@uvoo.io:DemoAppMe!987
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
-- provides: gen_random_uuid()
INSERT into users (username, password_hash, otp_enabled) values ('portaltester@uvoo.io', 'some password hash long', FALSE);
INSERT into apis (id, name, version, url) values (1, 'app1', 'v0.1.0-demo', '/api/demo/app1');
INSERT into apis (id, name, version, url) values (2, 'app2', 'v0.1.0-demo', '/api/demo/app2');
