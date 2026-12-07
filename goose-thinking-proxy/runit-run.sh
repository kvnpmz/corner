#!/bin/sh
exec 2>&1
exec /usr/bin/python3 /root/.config/goose/thinking-proxy/proxy.py
