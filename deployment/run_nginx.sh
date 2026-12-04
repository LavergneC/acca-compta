#!/usr/bin/env bash

# This will replace the '${DOLLAR}' within the nginx.conf.template with actual "$"
# We need to do that in order to manage both $DOMAIN that comes from the environment
# and $host, $remote_addr... that are from the nginx syntax
export DOLLAR='$'
envsubst < /etc/nginx/conf.d/nginx.conf.template > /etc/nginx/nginx.conf
nginx -g "daemon off;"
