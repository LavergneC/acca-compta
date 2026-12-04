#:!/bin/bash

python manage.py compilemessages -l fr
python manage.py migrate
python manage.py collectstatic --noinput

gunicorn config.wsgi:application -b 0.0.0.0:8000
