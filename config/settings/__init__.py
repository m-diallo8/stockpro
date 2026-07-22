"""
Configuration settings for STOCKPRO project.
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Determine which settings to use
ENVIRONMENT = os.getenv('DJANGO_ENVIRONMENT', 'development')

if ENVIRONMENT == 'production':
    from .production import *
elif ENVIRONMENT == 'test':
    from .test import *
else:
    from .development import *