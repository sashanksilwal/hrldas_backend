
from flask import Flask
from flask_restx import Api
from celery import Celery
from app.config import Config

# ----------------------------------------------------------
# Flask App Factory
# ----------------------------------------------------------
def create_app():
    flask_app = Flask(__name__)
    flask_app.config.from_object(Config)
    return flask_app


app = create_app()

api = Api(
    app,
    version="1.0",
    title="UTree Simulation API",
    description="API services for executing UTree weather models",
    security="apikey",              
    authorizations={
        "apikey": {
            "type": "apiKey",
            "in": "query",          
            "name": "api_key"
        }
    }
)


# ----------------------------------------------------------
# Celery Factory
# ----------------------------------------------------------
def make_celery(flask_app):
    celery = Celery(
        "app",                     
        broker=flask_app.config["CELERY_BROKER_URL"],
        backend=flask_app.config["CELERY_RESULT_BACKEND"],
        include=["app.tasks.hrldas_tasks"],  
    )

    celery.conf.update(flask_app.config)

    celery.autodiscover_tasks(["app.tasks"])  
    return celery


celery_app = make_celery(app)


# ----------------------------------------------------------
# Register Namespaces
# ----------------------------------------------------------
from app.api.hrldas import ns as hrldas_ns
api.add_namespace(hrldas_ns, path="/api/v1/hrldas")


# ----------------------------------------------------------
# For local dev (not used by Docker)
# ----------------------------------------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)