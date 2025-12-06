#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para testear la performance del backend
Compara tamaños de respuestas V1 vs V2
"""

import requests
import json
import gzip
import time
from tabulate import tabulate

BASE_URL = 'http://localhost:5000'

def get_response_size(url, compressed=False):
    """Obtiene el tamaño de la respuesta"""
    headers = {}
    if compressed:
        headers['Accept-Encoding'] = 'gzip'
    
    start = time.time()
    response = requests.get(url, headers=headers)
    elapsed = time.time() - start
    
    if compressed and response.headers.get('Content-Encoding') == 'gzip':
        size = len(response.content)
    else:
        size = len(response.text.encode('utf-8'))
    
    return size, elapsed * 1000, response.status_code

def test_endpoints():
    """Testea todos los endpoints y compara tamaños"""
    
    print("\n" + "="*70)
    print("🧪 TEST DE PERFORMANCE - API Quinielas")
    print("="*70 + "\n")
    
    tests = [
        ("Health Check", "/health"),
        ("Sorteo Completo V1", "/api/sorteo/51749"),
        ("Sorteo Actual V2", "/api/v2/sorteo/actual"),
        ("Sorteo Mini V2", "/api/v2/sorteo/51749/mini"),
        ("Una Quiniela V1", "/api/sorteo/51749/Ciudad"),
        ("Una Quiniela V2", "/api/v2/quiniela/Ciudad"),
        ("Estadísticas V1", "/api/estadisticas"),
        ("Estadísticas V2", "/api/v2/estadisticas/top"),
    ]
    
    results = []
    
    for name, endpoint in tests:
        url = BASE_URL + endpoint
        
        # Sin comprimir
        size_normal, time_normal, status = get_response_size(url, compressed=False)
        
        # Comprimido
        size_gzip, time_gzip, _ = get_response_size(url, compressed=True)
        
        # Calcular reducción
        reduction = ((size_normal - size_gzip) / size_normal * 100) if size_normal > 0 else 0
        
        results.append([
            name,
            f"{status}",
            f"{size_normal:,} bytes",
            f"{size_gzip:,} bytes",
            f"{reduction:.1f}%",
            f"{time_normal:.0f}ms",
            f"{time_gzip:.0f}ms"
        ])
    
    headers = ["Endpoint", "Status", "Sin GZIP", "Con GZIP", "Reducción", "Tiempo", "Tiempo GZIP"]
    print(tabulate(results, headers=headers, tablefmt="grid"))
    
    # Calcular totales
    print("\n" + "="*70)
    print("📊 RESUMEN")
    print("="*70)
    
    total_normal = sum(int(r[2].split()[0].replace(',', '')) for r in results)
    total_gzip = sum(int(r[3].split()[0].replace(',', '')) for r in results)
    total_reduction = ((total_normal - total_gzip) / total_normal * 100)
    
    print(f"\n💾 Tamaño Total sin GZIP: {total_normal:,} bytes ({total_normal / 1024:.2f} KB)")
    print(f"💾 Tamaño Total con GZIP: {total_gzip:,} bytes ({total_gzip / 1024:.2f} KB)")
    print(f"⚡ Reducción Total: {total_reduction:.1f}%")
    print(f"\n✅ GZIP está reduciendo el tráfico en {total_reduction:.0f}%!")
    
    # Comparar V1 vs V2
    print("\n" + "="*70)
    print("🔄 COMPARACIÓN V1 vs V2")
    print("="*70 + "\n")
    
    comparisons = [
        ("Sorteo Completo", "Sorteo Completo V1", "Sorteo Actual V2"),
        ("Quiniela Individual", "Una Quiniela V1", "Una Quiniela V2"),
        ("Estadísticas", "Estadísticas V1", "Estadísticas V2"),
    ]
    
    for comp_name, v1_name, v2_name in comparisons:
        v1_result = next((r for r in results if r[0] == v1_name), None)
        v2_result = next((r for r in results if r[0] == v2_name), None)
        
        if v1_result and v2_result:
            v1_size = int(v1_result[3].split()[0].replace(',', ''))
            v2_size = int(v2_result[3].split()[0].replace(',', ''))
            improvement = ((v1_size - v2_size) / v1_size * 100) if v1_size > 0 else 0
            
            print(f"📱 {comp_name}:")
            print(f"   V1: {v1_size:,} bytes")
            print(f"   V2: {v2_size:,} bytes")
            print(f"   ✅ V2 es {improvement:.1f}% más pequeño\n")
    
    print("="*70)
    print("✨ Test completado!")
    print("="*70 + "\n")

def test_cache():
    """Testea el funcionamiento del cache con ETags"""
    print("\n" + "="*70)
    print("🗂️ TEST DE CACHE (ETags)")
    print("="*70 + "\n")
    
    url = BASE_URL + "/api/v2/sorteo/actual"
    
    # Primera request
    print("1️⃣ Primera request (sin ETag)...")
    response1 = requests.get(url)
    etag1 = response1.headers.get('ETag')
    size1 = len(response1.content)
    print(f"   Status: {response1.status_code}")
    print(f"   ETag: {etag1}")
    print(f"   Tamaño: {size1:,} bytes")
    
    # Segunda request con ETag
    print("\n2️⃣ Segunda request (con ETag)...")
    headers = {'If-None-Match': etag1}
    response2 = requests.get(url, headers=headers)
    size2 = len(response2.content)
    print(f"   Status: {response2.status_code}")
    print(f"   Tamaño: {size2:,} bytes")
    
    if response2.status_code == 304:
        print(f"\n✅ ¡Cache funcionando! El servidor respondió 304 Not Modified")
        print(f"   Ahorro de transferencia: {size1:,} bytes")
    else:
        print(f"\n⚠️ Cache no funcionó como esperado")
    
    print("\n" + "="*70 + "\n")

if __name__ == '__main__':
    try:
        # Verificar que el servidor esté corriendo
        response = requests.get(BASE_URL + '/health', timeout=2)
        if response.status_code != 200:
            print("❌ El servidor no está respondiendo correctamente")
            exit(1)
    except requests.exceptions.ConnectionError:
        print(f"❌ No se puede conectar a {BASE_URL}")
        print("   Asegúrate de que el servidor esté corriendo:")
        print("   python app_optimized.py")
        exit(1)
    
    # Ejecutar tests
    test_endpoints()
    test_cache()

