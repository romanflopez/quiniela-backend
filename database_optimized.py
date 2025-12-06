#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Database Optimizada para máxima performance
Incluye: índices, consultas optimizadas, respuestas ligeras
"""

import sqlite3
import os
from functools import lru_cache


class DatabaseOptimized:
    """Clase de base de datos optimizada para performance"""
    
    def __init__(self, db_path='quinielas.db'):
        self.db_path = db_path
        self._verificar_db()
        self._crear_indices()
    
    def _verificar_db(self):
        """Verifica que la DB exista"""
        if not os.path.exists(self.db_path):
            print(f"⚠️ Base de datos no encontrada: {self.db_path}")
            self._crear_estructura()
        else:
            print(f"✅ Base de datos encontrada: {self.db_path}")
    
    def _crear_estructura(self):
        """Crea las tablas si no existen"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tabla de sorteos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sorteos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sorteo_id TEXT NOT NULL UNIQUE,
                fecha TEXT NOT NULL,
                fecha_scraping TEXT NOT NULL
            )
        ''')
        
        # Tabla de quinielas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS quinielas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sorteo_id TEXT NOT NULL,
                nombre TEXT NOT NULL,
                modalidad TEXT,
                letras TEXT,
                fecha_creacion TEXT NOT NULL,
                UNIQUE(sorteo_id, nombre),
                FOREIGN KEY (sorteo_id) REFERENCES sorteos(sorteo_id)
            )
        ''')
        
        # Tabla de números
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS numeros (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                quiniela_id INTEGER NOT NULL,
                posicion TEXT NOT NULL,
                numero TEXT NOT NULL,
                FOREIGN KEY (quiniela_id) REFERENCES quinielas(id)
            )
        ''')
        
        conn.commit()
        conn.close()
        print("✅ Estructura de base de datos creada")
    
    def _crear_indices(self):
        """Crea índices para optimizar consultas"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Índices para sorteos
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_sorteos_id ON sorteos(sorteo_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_sorteos_fecha ON sorteos(fecha DESC)')
        
        # Índices para quinielas
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_quinielas_sorteo ON quinielas(sorteo_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_quinielas_nombre ON quinielas(nombre)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_quinielas_sorteo_nombre ON quinielas(sorteo_id, nombre)')
        
        # Índices para números
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_numeros_quiniela ON numeros(quiniela_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_numeros_numero ON numeros(numero)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_numeros_posicion ON numeros(posicion)')
        
        conn.commit()
        conn.close()
        print("✅ Índices creados/verificados")
    
    def _get_connection(self):
        """Obtiene conexión optimizada a la base de datos"""
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        # Optimizaciones de SQLite
        conn.execute('PRAGMA journal_mode=WAL')  # Write-Ahead Logging
        conn.execute('PRAGMA synchronous=NORMAL')  # Balance entre velocidad y seguridad
        conn.execute('PRAGMA cache_size=10000')  # Cache de 10MB
        conn.execute('PRAGMA temp_store=MEMORY')  # Temp tables en memoria
        return conn
    
    # ==================== CONSULTAS BÁSICAS ====================
    
    def get_sorteos(self, limite=20):
        """Obtiene lista de sorteos disponibles"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT sorteo_id, fecha, fecha_scraping 
            FROM sorteos 
            ORDER BY sorteo_id DESC 
            LIMIT ?
        ''', (limite,))
        
        sorteos = [
            {
                'sorteo_id': row[0],
                'fecha': row[1],
                'fecha_scraping': row[2]
            }
            for row in cursor.fetchall()
        ]
        
        conn.close()
        return sorteos
    
    def get_quiniela(self, sorteo_id, nombre_quiniela):
        """Obtiene una quiniela específica"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT q.id, q.nombre, q.modalidad, q.letras
            FROM quinielas q
            WHERE q.sorteo_id = ? AND q.nombre = ?
        ''', (sorteo_id, nombre_quiniela))
        
        row = cursor.fetchone()
        if not row:
            conn.close()
            return None
        
        q_id, nombre, modalidad, letras = row
        
        # Obtener números
        cursor.execute('''
            SELECT posicion, numero
            FROM numeros
            WHERE quiniela_id = ?
            ORDER BY CAST(posicion AS INTEGER)
        ''', (q_id,))
        
        numeros = [
            {'posicion': pos, 'numero': num}
            for pos, num in cursor.fetchall()
        ]
        
        conn.close()
        
        return {
            'nombre_quiniela': nombre,
            'sorteo_id': sorteo_id,
            'modalidad': modalidad,
            'letras': letras,
            'numeros': numeros,
            'cantidad_numeros': len(numeros)
        }
    
    def get_todas_quinielas(self, sorteo_id):
        """Obtiene todas las quinielas de un sorteo"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT q.id, q.nombre, q.modalidad, q.letras
            FROM quinielas q
            WHERE q.sorteo_id = ?
            ORDER BY q.nombre
        ''', (sorteo_id,))
        
        quinielas = []
        for q_id, nombre, modalidad, letras in cursor.fetchall():
            # Obtener números
            cursor.execute('''
                SELECT posicion, numero
                FROM numeros
                WHERE quiniela_id = ?
                ORDER BY CAST(posicion AS INTEGER)
            ''', (q_id,))
            
            numeros = [
                {'posicion': pos, 'numero': num}
                for pos, num in cursor.fetchall()
            ]
            
            quinielas.append({
                'nombre_quiniela': nombre,
                'sorteo_id': sorteo_id,
                'modalidad': modalidad,
                'letras': letras,
                'numeros': numeros,
                'cantidad_numeros': len(numeros)
            })
        
        conn.close()
        return quinielas
    
    # ==================== VERSIONES LIGERAS (V2) ====================
    
    def get_sorteo_actual_ligero(self):
        """Versión ultra-ligera del sorteo más reciente"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Obtener sorteo más reciente
        cursor.execute('''
            SELECT sorteo_id, fecha 
            FROM sorteos 
            ORDER BY sorteo_id DESC 
            LIMIT 1
        ''')
        
        sorteo_row = cursor.fetchone()
        if not sorteo_row:
            conn.close()
            return None
        
        sorteo_id, fecha = sorteo_row
        
        # Obtener quinielas con números (JOIN optimizado)
        cursor.execute('''
            SELECT 
                q.nombre,
                q.modalidad,
                q.letras,
                GROUP_CONCAT(n.numero, ',') as numeros
            FROM quinielas q
            LEFT JOIN numeros n ON n.quiniela_id = q.id
            WHERE q.sorteo_id = ?
            GROUP BY q.id, q.nombre, q.modalidad, q.letras
            ORDER BY q.nombre
        ''', (sorteo_id,))
        
        quinielas = []
        for nombre, modalidad, letras, numeros_str in cursor.fetchall():
            quiniela = {
                'n': nombre,  # 'n' en vez de 'nombre_quiniela' para ahorrar bytes
                'nums': numeros_str.split(',') if numeros_str else []
            }
            if modalidad:
                quiniela['m'] = modalidad
            if letras:
                quiniela['l'] = letras
            quinielas.append(quiniela)
        
        conn.close()
        
        return {
            'success': True,
            's': sorteo_id,  # 's' en vez de 'sorteo_id'
            'f': fecha,  # 'f' en vez de 'fecha'
            'q': quinielas  # 'q' en vez de 'quinielas'
        }
    
    def get_quiniela_actual_ligera(self, nombre_quiniela):
        """Solo una quiniela del sorteo actual - ultra ligero"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Obtener sorteo más reciente
        cursor.execute('''
            SELECT sorteo_id 
            FROM sorteos 
            ORDER BY sorteo_id DESC 
            LIMIT 1
        ''')
        
        sorteo_row = cursor.fetchone()
        if not sorteo_row:
            conn.close()
            return None
        
        sorteo_id = sorteo_row[0]
        
        # Obtener solo esta quiniela
        cursor.execute('''
            SELECT 
                q.id,
                q.modalidad,
                q.letras
            FROM quinielas q
            WHERE q.sorteo_id = ? AND q.nombre = ?
            LIMIT 1
        ''', (sorteo_id, nombre_quiniela))
        
        row = cursor.fetchone()
        if not row:
            conn.close()
            return None
        
        q_id, modalidad, letras = row
        
        # Obtener números en una sola consulta
        cursor.execute('''
            SELECT numero
            FROM numeros
            WHERE quiniela_id = ?
            ORDER BY CAST(posicion AS INTEGER)
        ''', (q_id,))
        
        numeros = [row[0] for row in cursor.fetchall()]
        
        conn.close()
        
        result = {'s': sorteo_id, 'nums': numeros}
        if modalidad:
            result['m'] = modalidad
        if letras:
            result['l'] = letras
        
        return result
    
    def get_sorteo_mini(self, sorteo_id):
        """Versión MINI - solo arrays de números"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                q.nombre,
                GROUP_CONCAT(n.numero, ',') as numeros
            FROM quinielas q
            LEFT JOIN numeros n ON n.quiniela_id = q.id
            WHERE q.sorteo_id = ?
            GROUP BY q.id, q.nombre
            ORDER BY q.nombre
        ''', (sorteo_id,))
        
        quinielas = {}
        for nombre, numeros_str in cursor.fetchall():
            # Usar nombre corto como key
            key = nombre.replace(' ', '')[:3].lower()  # "bue", "ciu", "cor", "san"
            quinielas[key] = numeros_str.split(',') if numeros_str else []
        
        conn.close()
        return quinielas
    
    # ==================== BÚSQUEDA ====================
    
    def buscar_numero(self, numero, sorteo_id=None):
        """Busca en qué quinielas salió un número"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        if sorteo_id:
            cursor.execute('''
                SELECT q.nombre, q.sorteo_id, n.posicion, n.numero
                FROM numeros n
                JOIN quinielas q ON n.quiniela_id = q.id
                WHERE n.numero = ? AND q.sorteo_id = ?
            ''', (numero, sorteo_id))
        else:
            cursor.execute('''
                SELECT q.nombre, q.sorteo_id, n.posicion, n.numero
                FROM numeros n
                JOIN quinielas q ON n.quiniela_id = q.id
                WHERE n.numero = ?
                ORDER BY q.sorteo_id DESC
                LIMIT 50
            ''', (numero,))
        
        resultados = [
            {
                'quiniela': row[0],
                'sorteo_id': row[1],
                'posicion': row[2],
                'numero': row[3]
            }
            for row in cursor.fetchall()
        ]
        
        conn.close()
        return resultados
    
    # ==================== ESTADÍSTICAS ====================
    
    def get_estadisticas(self, nombre_quiniela=None, limite=20):
        """Obtiene estadísticas de números más frecuentes"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        if nombre_quiniela:
            cursor.execute('''
                SELECT n.numero, COUNT(*) as veces
                FROM numeros n
                JOIN quinielas q ON n.quiniela_id = q.id
                WHERE q.nombre = ?
                GROUP BY n.numero
                ORDER BY veces DESC
                LIMIT ?
            ''', (nombre_quiniela, limite))
        else:
            cursor.execute('''
                SELECT n.numero, COUNT(*) as veces
                FROM numeros n
                GROUP BY n.numero
                ORDER BY veces DESC
                LIMIT ?
            ''', (limite,))
        
        stats = [
            {'numero': row[0], 'veces': row[1]}
            for row in cursor.fetchall()
        ]
        
        conn.close()
        return stats
    
    def get_estadisticas_ligeras(self, nombre_quiniela=None, limite=10):
        """Versión ligera de estadísticas - solo array de números"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        if nombre_quiniela:
            cursor.execute('''
                SELECT n.numero
                FROM numeros n
                JOIN quinielas q ON n.quiniela_id = q.id
                WHERE q.nombre = ?
                GROUP BY n.numero
                ORDER BY COUNT(*) DESC
                LIMIT ?
            ''', (nombre_quiniela, limite))
        else:
            cursor.execute('''
                SELECT n.numero
                FROM numeros n
                GROUP BY n.numero
                ORDER BY COUNT(*) DESC
                LIMIT ?
            ''', (limite,))
        
        # Solo array de números
        stats = [row[0] for row in cursor.fetchall()]
        
        conn.close()
        return stats
    
    # ==================== ADMIN ====================
    
    def get_server_stats(self):
        """Estadísticas del servidor"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Total sorteos
        cursor.execute('SELECT COUNT(*) FROM sorteos')
        total_sorteos = cursor.fetchone()[0]
        
        # Total quinielas
        cursor.execute('SELECT COUNT(*) FROM quinielas')
        total_quinielas = cursor.fetchone()[0]
        
        # Total números
        cursor.execute('SELECT COUNT(*) FROM numeros')
        total_numeros = cursor.fetchone()[0]
        
        # Sorteo más reciente
        cursor.execute('SELECT sorteo_id, fecha FROM sorteos ORDER BY sorteo_id DESC LIMIT 1')
        sorteo_reciente = cursor.fetchone()
        
        # Tamaño de DB
        cursor.execute("SELECT page_count * page_size as size FROM pragma_page_count(), pragma_page_size()")
        db_size = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'total_sorteos': total_sorteos,
            'total_quinielas': total_quinielas,
            'total_numeros': total_numeros,
            'sorteo_reciente': {
                'sorteo_id': sorteo_reciente[0],
                'fecha': sorteo_reciente[1]
            } if sorteo_reciente else None,
            'db_size_bytes': db_size,
            'db_size_mb': round(db_size / (1024 * 1024), 2)
        }

