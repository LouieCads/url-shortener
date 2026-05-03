import os
from flask import Flask

from db import init_db, init_app
from routes import bp


def create_app(test_config=None):
    app = Flask(__name__)

    app.config['DATABASE'] = os.path.join(app.instance_path, 'urls.db')

    if test_config:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)

    init_app(app)

    with app.app_context():
        init_db()

    app.register_blueprint(bp)

    return app


if __name__ == '__main__':
    create_app().run(debug=True)
