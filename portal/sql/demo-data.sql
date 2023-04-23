INSERT into user_apis (api_id, user_id, monthly_requests, total_requests) values (1, 1, 0, 0);
INSERT into user_apis (api_id, user_id, monthly_requests, total_requests) values (2, 1, 0, 0);
INSERT into access_tokens (user_id, access_token, note) values ('myrandomtoken', 'ci/cd tests token');
INSERT INTO prov_client (name, token, ips) VALUES ('somehost.uvoo.io', 'myuuidor random token', 'ipaddr/32')
