#!/usr/bin/env bash
set -e
# Gen keys in PEM format

openssl genrsa -out jwt_rsa_key 4096
openssl rsa -in jwt_rsa_key -pubout -out jwt_rsa_key.pub
openssl genpkey -algorithm ed25519 -outform PEM -out jwt_ed25519_key 
openssl pkey -in jwt_ed25519_key -pubout -outform PEM -out jwt_ed25519_key.pub

# ssh-keygen -q -t rsa -N '' <<< ""$'\n'"y" 2>&1 >/dev/null
# ssh-keygen -t rsa -b 4096 -m PEM -N '' -f jwt_rsa_private_key 
