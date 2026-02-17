import os
from django.core.wsgi import get_wsgi_application

# This tells Django to use your settings file
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

application = get_wsgi_application()