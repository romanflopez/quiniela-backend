#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Clase Database para manejar todas las consultas a SQLite
"""

import sqlite3
import os


class Database:
    """Maneja todas las operaciones con la base de datos"""
    
    def __init__(self, db_path='quinielas.db'):
        self.db_path = db_path
        self._verificar_db()
    
    def _verificar_db(self):
        """Verifica que la DB exista, si no la crea"""
        if not os.path.exists(self.db_path):
            print(f"⚠️ Base de datos no encontrada: {self.db_path}")
            print("   Creando estructura...")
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
    
    def _get_connection(self):
        """Obtiene conexión a la base de datos"""
        return sqlite3.connect(self.db_path)
    
    # ==================== CONSULTAS ====================
    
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



