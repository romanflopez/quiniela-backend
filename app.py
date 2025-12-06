#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Backend API para App de Quinielas
Endpoints REST para consultar sorteos y quinielas
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import os
from database import Database

app = Flask(__name__)
CORS(app)  # Permitir requests desde cualquier origen

# Inicializar base de datos
db = Database()

# ==================== HEALTH CHECK ====================

@app.route('/')
def home():
    """Página de inicio"""
    return jsonify({
        'app': '🎲 Quinielas API',
        'version': '1.0.0',
        'status': 'running',
        'endpoints': {
            'sorteos': '/api/sorteos',
            'sorteo': '/api/sorteo/<sorteo_id>',
            'quiniela': '/api/sorteo/<sorteo_id>/<quiniela>',
            'buscar': '/api/buscar/<numero>',
            'estadisticas': '/api/estadisticas'
        }
    })


@app.route('/health')
def health():
    """Health check"""
    return jsonify({'status': 'healthy'}), 200


# ==================== API ENDPOINTS ====================

@app.route('/api/sorteos')
def get_sorteos():
    """
    GET /api/sorteos?limite=20
    
    Retorna lista de sorteos disponibles
    """
    try:
        limite = request.args.get('limite', 20, type=int)
        sorteos = db.get_sorteos(limite=limite)
        
        return jsonify({
            'success': True,
            'total': len(sorteos),
            'sorteos': sorteos
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/sorteo/<sorteo_id>')
def get_sorteo(sorteo_id):
    """
    GET /api/sorteo/51749
    
    Retorna todas las quinielas de un sorteo específico
    """
    try:
        quinielas = db.get_todas_quinielas(sorteo_id)
        
        if not quinielas:
            return jsonify({
                'success': False,
                'error': 'Sorteo no encontrado'
            }), 404
        
        return jsonify({
            'success': True,
            'sorteo_id': sorteo_id,
            'total_quinielas': len(quinielas),
            'data': quinielas
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/sorteo/<sorteo_id>/<quiniela>')
def get_quiniela_especifica(sorteo_id, quiniela):
    """
    GET /api/sorteo/51749/Ciudad
    
    Retorna una quiniela específica de un sorteo
    """
    try:
        data = db.get_quiniela(sorteo_id, quiniela)
        
        if not data:
            return jsonify({
                'success': False,
                'error': f'Quiniela "{quiniela}" no encontrada en sorteo {sorteo_id}'
            }), 404
        
        return jsonify({
            'success': True,
            'data': data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/buscar/<numero>')
def buscar_numero(numero):
    """
    GET /api/buscar/7241?sorteo_id=51749
    
    Busca un número en sorteos
    """
    try:
        sorteo_id = request.args.get('sorteo_id', None)
        resultados = db.buscar_numero(numero, sorteo_id=sorteo_id)
        
        return jsonify({
            'success': True,
            'numero': numero,
            'encontrado': len(resultados) > 0,
            'total': len(resultados),
            'resultados': resultados
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/estadisticas')
def get_estadisticas():
    """
    GET /api/estadisticas?quiniela=Ciudad
    
    Retorna estadísticas de números más frecuentes
    """
    try:
        quiniela = request.args.get('quiniela', None)
        stats = db.get_estadisticas(nombre_quiniela=quiniela)
        
        return jsonify({
            'success': True,
            'quiniela': quiniela or 'Todas',
            'top_20': stats
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# ==================== WEBHOOK ====================

@app.route('/webhook/actualizar', methods=['POST'])
def webhook_actualizar():
    """
    POST /webhook/actualizar
    
    Webhook que llama GitHub Actions cuando actualiza la DB
    Aquí puedes agregar lógica para enviar notificaciones push
    """
    try:
        data = request.json or {}
        
        # Log del trigger
        print(f"📢 Webhook recibido: {data}")
        
        # TODO: Aquí enviarías notificación push via Firebase
        # enviar_notificacion_push(data)
        
        return jsonify({
            'success': True,
            'message': 'Webhook procesado'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'error': 'Endpoint no encontrado'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'success': False,
        'error': 'Error interno del servidor'
    }), 500


# ==================== MAIN ====================

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('DEBUG', 'False') == 'True'
    
    print("\n" + "="*60)
    print("🎲 QUINIELAS API")
    print("="*60)
    print(f"📡 Puerto: {port}")
    print(f"🔧 Debug: {debug}")
    print(f"📊 Base de datos: {'Conectada' if db else 'Error'}")
    print("="*60 + "\n")
    
    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug
    )



