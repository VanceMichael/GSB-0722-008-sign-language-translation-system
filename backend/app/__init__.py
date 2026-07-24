from flask import Flask
from flask_cors import CORS
from app.config import Config


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    from app.routes.sign_language import sign_language_bp
    from app.routes.learning import learning_bp
    from app.routes.tts import tts_bp
    
    app.register_blueprint(sign_language_bp, url_prefix='/api/sign-language')
    app.register_blueprint(learning_bp, url_prefix='/api/learning')
    app.register_blueprint(tts_bp, url_prefix='/api/tts')
    
    @app.route('/api/health')
    def health_check():
        return {'status': 'healthy', 'message': '手语识别翻译系统运行正常'}
    
    return app
