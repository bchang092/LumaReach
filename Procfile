release: python -c "from lifeline_core.repository import directory; directory()" && python manage.py migrate --noinput
web: gunicorn BmoreLline.wsgi
