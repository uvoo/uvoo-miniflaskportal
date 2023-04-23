-- This is assuming fresh db - user insert to users has id=1.
-- user:pass for testing is portaltester@uvoo.io:DemoAppMe!987
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
-- provides: gen_random_uuid()
INSERT into users (username, password_hash, otp_enabled) values ('portaltester@uvoo.io', 'some password hash long', FALSE);
INSERT into apis (name, version, url) values ('app1', 'v0.1.0-beta', 'https://api.portal.uvoo.io/path1/');
INSERT into apis (name, version, url) values ('app2', 'v0.1.0-beta', 'https://api.portal.uvoo.io/path2/');
