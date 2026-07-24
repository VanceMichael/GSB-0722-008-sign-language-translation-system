from flask import Blueprint, jsonify
from app.services.sign_recognition import SignRecognitionService


learning_bp = Blueprint('learning', __name__)

sign_recognition_service = SignRecognitionService()


@learning_bp.route('/content', methods=['GET'])
def get_learning_content():
    try:
        content = sign_recognition_service.get_learning_content()
        
        return jsonify({
            'success': True,
            'content': {
                'letters': content['letters'],
                'words': content['words']
            }
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取学习内容时发生错误: {str(e)}'
        }), 500


@learning_bp.route('/letters', methods=['GET'])
def get_all_letters():
    try:
        letters = sign_recognition_service.static_recognizer.get_all_letters()
        
        return jsonify({
            'success': True,
            'letters': letters,
            'count': len(letters)
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取字母列表时发生错误: {str(e)}'
        }), 500


@learning_bp.route('/letters/<char>', methods=['GET'])
def get_letter_detail(char):
    try:
        letters = sign_recognition_service.static_recognizer.get_all_letters()
        
        letter = next((l for l in letters if l['char'].upper() == char.upper()), None)
        
        if not letter:
            return jsonify({
                'success': False,
                'message': f'未找到字母: {char}'
            }), 404
        
        return jsonify({
            'success': True,
            'letter': letter
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取字母详情时发生错误: {str(e)}'
        }), 500


@learning_bp.route('/words', methods=['GET'])
def get_all_words():
    try:
        words = sign_recognition_service.dynamic_recognizer.get_all_words()
        
        word_types = {}
        for word in words:
            word_type = word['type']
            if word_type not in word_types:
                word_types[word_type] = []
            word_types[word_type].append(word)
        
        return jsonify({
            'success': True,
            'words': words,
            'grouped_by_type': word_types,
            'count': len(words)
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取词汇列表时发生错误: {str(e)}'
        }), 500


@learning_bp.route('/words/<word>', methods=['GET'])
def get_word_detail(word):
    try:
        words = sign_recognition_service.dynamic_recognizer.get_all_words()
        
        word_detail = next((w for w in words if w['word'] == word), None)
        
        if not word_detail:
            return jsonify({
                'success': False,
                'message': f'未找到词汇: {word}'
            }), 404
        
        return jsonify({
            'success': True,
            'word': word_detail
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取词汇详情时发生错误: {str(e)}'
        }), 500


@learning_bp.route('/categories', methods=['GET'])
def get_categories():
    try:
        words = sign_recognition_service.dynamic_recognizer.get_all_words()
        
        categories = {}
        for word in words:
            word_type = word['type']
            if word_type not in categories:
                categories[word_type] = {
                    'name': get_type_name(word_type),
                    'count': 0,
                    'words': []
                }
            categories[word_type]['count'] += 1
            categories[word_type]['words'].append(word)
        
        return jsonify({
            'success': True,
            'categories': categories
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取分类时发生错误: {str(e)}'
        }), 500


def get_type_name(word_type):
    type_names = {
        'greeting': '问候语',
        'expression': '常用表达',
        'pronoun': '代词',
        'emotion': '情感表达',
        'noun': '名词',
        'verb': '动词'
    }
    return type_names.get(word_type, word_type)
