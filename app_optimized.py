#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Backend API OPTIMIZADO para App de Quinielas
Diseñado para máxima performance en dispositivos viejos
"""

from flask import Flask, jsonify, request, make_response
from flask_cors import CORS
from flask_compress import Compress
from flask_caching import Cache
import os
import hashlib
import json
from functools import wraps
from database_optimized import DatabaseOptimized

# ==================== CONFIGURACIÓN ====================

app = Flask(__name__)

# CORS optimizado - solo orígenes específicos en producción
CORS(app, resources={
    r"/api/*": {
        "origins": "*",  # En producción cambiar a dominios específicos
        "methods": ["GET"],
        "max_age": 3600  # Cache preflight por 1 hora
    }
})

# Compresión GZIP para todas las respuestas
Compress(app)
app.config['COMPRESS_MIMETYPES'] = [
    'application/json',
    'text/html',
    'text/css',
    'text/javascript'
]
app.config['COMPRESS_MIN_SIZE'] = 500  # Comprimir si > 500 bytes

# Cache en memoria (simple-cache para desarrollo, Redis para producción)
cache_config = {
    'CACHE_TYPE': 'SimpleCache',  # Cambiar a 'RedisCache' en producción
    'CACHE_DEFAULT_TIMEOUT': 300,  # 5 minutos por defecto
}

# Si hay REDIS_URL, usar Redis
if os.getenv('REDIS_URL'):
    cache_config['CACHE_TYPE'] = 'RedisCache'
    cache_config['CACHE_REDIS_URL'] = os.getenv('REDIS_URL')

cache = Cache(app, config=cache_config)

# Base de datos
db = DatabaseOptimized()

# ==================== UTILIDADES ====================

def generate_etag(data):
    """Genera ETag para cache del cliente"""
    json_str = json.dumps(data, sort_keys=True)
    return hashlib.md5(json_str.encode()).hexdigest()

def check_etag(etag):
    """Verifica si el cliente tiene la versión cacheada"""
    client_etag = request.headers.get('If-None-Match')
    return client_etag == etag

def cached_response(timeout=300):
    """Decorador para respuestas cacheadas con ETag"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Generar cache key
            cache_key = f.__name__ + '_' + '_'.join(str(v) for v in args) + '_' + '_'.join(f"{k}={v}" for k, v in sorted(request.args.items()))
            
            # Intentar obtener del cache
            cached_data = cache.get(cache_key)
            
            if cached_data:
                etag = generate_etag(cached_data)
                
                # Si el cliente tiene la misma versión, retornar 304
                if check_etag(etag):
                    return '', 304
                
                response = make_response(jsonify(cached_data))
                response.headers['ETag'] = etag
                response.headers['Cache-Control'] = f'public, max-age={timeout}'
                return response
            
            # Si no está en cache, ejecutar función
            result = f(*args, **kwargs)
            
            # Guardar en cache
            if isinstance(result, dict):
                cache.set(cache_key, result, timeout=timeout)
                etag = generate_etag(result)
                response = make_response(jsonify(result))
                response.headers['ETag'] = etag
                response.headers['Cache-Control'] = f'public, max-age={timeout}'
                return response
            
            return result
        
        return decorated_function
    return decorator

def json_response(data, status=200, cache_time=None):
    """Respuesta JSON optimizada"""
    # JSON sin espacios para minimizar tamaño
    response = make_response(
        json.dumps(data, separators=(',', ':'), ensure_ascii=False),
        status
    )
    response.headers['Content-Type'] = 'application/json; charset=utf-8'
    
    if cache_time:
        etag = generate_etag(data)
        response.headers['ETag'] = etag
        response.headers['Cache-Control'] = f'public, max-age={cache_time}'
        
        if check_etag(etag):
            return '', 304
    
    return response

# ==================== HEALTH CHECK ====================

@app.route('/')
def home():
    """Página de inicio"""
    return jsonify({
        'app': 'Quinielas API',
        'version': '2.0.0',
        'status': 'running',
        'optimizations': ['gzip', 'caching', 'etag', 'indexed-db'],
        'endpoints': {
            'health': '/health',
            'sorteos': '/api/sorteos',
            'sorteo_actual': '/api/sorteo/actual',
            'sorteo': '/api/sorteo/<sorteo_id>',
            'quiniela': '/api/sorteo/<sorteo_id>/<quiniela>',
            'buscar': '/api/buscar/<numero>',
            'estadisticas': '/api/estadisticas',
            'version_ligera': '/api/v2/*'
        }
    })

@app.route('/health')
@cache.cached(timeout=60)
def health():
    """Health check"""
    return jsonify({
        'status': 'healthy',
        'cache': cache_config['CACHE_TYPE'],
        'compression': 'gzip'
    })

# ==================== API ENDPOINTS V1 (Compatibilidad) ====================

@app.route('/api/sorteos')
@cached_response(timeout=300)  # Cache 5 minutos
def get_sorteos():
    """Lista de sorteos disponibles"""
    try:
        limite = request.args.get('limite', 20, type=int)
        sorteos = db.get_sorteos(limite=limite)
        
        return {
            'success': True,
            'total': len(sorteos),
            'sorteos': sorteos
        }
    except Exception as e:
        return json_response({
            'success': False,
            'error': str(e)
        }, 500)

@app.route('/api/sorteo/<sorteo_id>')
@cached_response(timeout=600)  # Cache 10 minutos
def get_sorteo(sorteo_id):
    """Todas las quinielas de un sorteo"""
    try:
        quinielas = db.get_todas_quinielas(sorteo_id)
        
        if not quinielas:
            return json_response({
                'success': False,
                'error': 'Sorteo no encontrado'
            }, 404)
        
        return {
            'success': True,
            'sorteo_id': sorteo_id,
            'total_quinielas': len(quinielas),
            'data': quinielas
        }
    except Exception as e:
        return json_response({
            'success': False,
            'error': str(e)
        }, 500)

@app.route('/api/sorteo/<sorteo_id>/<quiniela>')
@cached_response(timeout=600)
def get_quiniela_especifica(sorteo_id, quiniela):
    """Una quiniela específica"""
    try:
        data = db.get_quiniela(sorteo_id, quiniela)
        
        if not data:
            return json_response({
                'success': False,
                'error': f'Quiniela "{quiniela}" no encontrada'
            }, 404)
        
        return {'success': True, 'data': data}
    except Exception as e:
        return json_response({
            'success': False,
            'error': str(e)
        }, 500)

# ==================== API V2 - OPTIMIZADA PARA MÓVILES ====================

@app.route('/api/v2/sorteo/actual')
@cached_response(timeout=180)  # Cache 3 minutos (más frecuente)
def get_sorteo_actual_v2():
    """
    Versión ultra-ligera del sorteo actual
    Optimizada para dispositivos viejos
    """
    try:
        sorteo = db.get_sorteo_actual_ligero()
        
        if not sorteo:
            return json_response({
                'success': False,
                'error': 'No hay sorteos disponibles'
            }, 404)
        
        return sorteo
    except Exception as e:
        return json_response({
            'success': False,
            'error': str(e)
        }, 500)

@app.route('/api/v2/quiniela/<quiniela_nombre>')
@cached_response(timeout=300)
def get_quiniela_actual_v2(quiniela_nombre):
    """
    Solo UNA quiniela del sorteo actual
    Ultra optimizado - respuesta pequeña
    """
    try:
        data = db.get_quiniela_actual_ligera(quiniela_nombre)
        
        if not data:
            return json_response({
                'success': False,
                'error': f'Quiniela "{quiniela_nombre}" no encontrada'
            }, 404)
        
        return {'success': True, 'data': data}
    except Exception as e:
        return json_response({
            'success': False,
            'error': str(e)
        }, 500)

@app.route('/api/v2/sorteo/<sorteo_id>/mini')
@cached_response(timeout=600)
def get_sorteo_mini_v2(sorteo_id):
    """
    Versión mini - solo números, sin metadata
    Para dispositivos MUY limitados
    """
    try:
        data = db.get_sorteo_mini(sorteo_id)
        
        if not data:
            return json_response({
                'success': False,
                'error': 'Sorteo no encontrado'
            }, 404)
        
        return {'success': True, 'sorteo_id': sorteo_id, 'quinielas': data}
    except Exception as e:
        return json_response({
            'success': False,
            'error': str(e)
        }, 500)

@app.route('/api/v2/estadisticas/top')
@cached_response(timeout=3600)  # Cache 1 hora
def get_stats_top_v2():
    """
    Top 10 números más frecuentes
    Versión ultra-ligera
    """
    try:
        quiniela = request.args.get('q', None)
        stats = db.get_estadisticas_ligeras(nombre_quiniela=quiniela, limite=10)
        
        return {'success': True, 'top': stats}
    except Exception as e:
        return json_response({
            'success': False,
            'error': str(e)
        }, 500)

# ==================== BÚSQUEDA ====================

@app.route('/api/buscar/<numero>')
@cached_response(timeout=600)
def buscar_numero(numero):
    """Busca un número en sorteos"""
    try:
        sorteo_id = request.args.get('sorteo_id', None)
        resultados = db.buscar_numero(numero, sorteo_id=sorteo_id)
        
        return {
            'success': True,
            'numero': numero,
            'encontrado': len(resultados) > 0,
            'total': len(resultados),
            'resultados': resultados
        }
    except Exception as e:
        return json_response({
            'success': False,
            'error': str(e)
        }, 500)

# ==================== ESTADÍSTICAS ====================

@app.route('/api/estadisticas')
@cached_response(timeout=3600)  # Cache 1 hora
def get_estadisticas():
    """Estadísticas de números más frecuentes"""
    try:
        quiniela = request.args.get('quiniela', None)
        limite = request.args.get('limite', 20, type=int)
        stats = db.get_estadisticas(nombre_quiniela=quiniela, limite=limite)
        
        return {
            'success': True,
            'quiniela': quiniela or 'Todas',
            f'top_{limite}': stats
        }
    except Exception as e:
        return json_response({
            'success': False,
            'error': str(e)
        }, 500)

# ==================== ADMIN ====================

@app.route('/api/admin/cache/clear', methods=['POST'])
def clear_cache():
    """Limpia el cache (solo en desarrollo)"""
    if os.getenv('FLASK_ENV') == 'production':
        return json_response({
            'success': False,
            'error': 'No disponible en producción'
        }, 403)
    
    cache.clear()
    return jsonify({
        'success': True,
        'message': 'Cache limpiado'
    })

@app.route('/api/admin/stats')
def admin_stats():
    """Estadísticas del servidor"""
    try:
        stats = db.get_server_stats()
        return jsonify({
            'success': True,
            'stats': stats,
            'cache_type': cache_config['CACHE_TYPE']
        })
    except Exception as e:
        return json_response({
            'success': False,
            'error': str(e)
        }, 500)

# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return json_response({
        'success': False,
        'error': 'Endpoint no encontrado'
    }, 404)

@app.errorhandler(500)
def internal_error(error):
    return json_response({
        'success': False,
        'error': 'Error interno del servidor'
    }, 500)

@app.errorhandler(429)
def ratelimit_handler(e):
    return json_response({
        'success': False,
        'error': 'Demasiadas solicitudes. Intenta más tarde.'
    }, 429)

# ==================== MAIN ====================

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_ENV', 'development') == 'development'
    
    print("\n" + "="*60)
    print("🎲 QUINIELAS API v2.0 - OPTIMIZADA")
    print("="*60)
    print(f"📡 Puerto: {port}")
    print(f"🔧 Modo: {'Desarrollo' if debug else 'Producción'}")
    print(f"📊 Base de datos: {'Conectada' if db else 'Error'}")
    print(f"💾 Cache: {cache_config['CACHE_TYPE']}")
    print(f"🗜️  Compresión: GZIP activada")
    print(f"⚡ Optimizaciones: ETags, Índices, Respuestas minificadas")
    print("="*60 + "\n")
    
    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug,
        threaded=True  # Múltiples threads para mejor performance
    )

