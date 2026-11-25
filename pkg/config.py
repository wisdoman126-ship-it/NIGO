

import os
from dotenv import load_dotenv



class generalConfig(object):
    APP_NAME = 'digital_agriculture_app'
    ADMIN_EMAIL = 'samuelisogie222@gmail.com'
    SECRET_KEY = 'weaksecuritykey'
    
    
class DevelopmentConfig(generalConfig):
    SECRET_KEY =os.getenv('SECRET_KEY')
    SQLALCHEMY_DATABASE_URI = 'mysql+mysqlconnector://root:@localhost/digital_agriculture_app'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    
    