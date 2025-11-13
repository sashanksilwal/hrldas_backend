from flask import Flask
from flask_restx import Api
from celery import Celery
from .config import Config

# ✅ Rename variable to avoid shadowing the app/api module
api_restx = Api(
    title='UTree Simulation API',
    version='1.0',
    description='API services for executing UTree weather models'
)

celery = Celery(__name__, broker=Config.CELERY_BROKER_URL, backend=Config.CELERY_RESULT_BACKEND)

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Register namespaces
    from .api.hrldas import ns as hrldas_ns
    api_restx.add_namespace(hrldas_ns, path='/api/v1/hrldas')
    api_restx.init_app(app)

    # Link Flask app to Celery
    celery.conf.update(app.config)

    return app
