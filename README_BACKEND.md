# 🎲 Quinielas API - Backend Optimizado v2.0

Backend REST API ultra-optimizado para servir datos de quinielas a aplicaciones móviles con dispositivos viejos.

## 🚀 Características de Performance

### Optimizaciones Implementadas:

1. **🗜️ Compresión GZIP**
   - Todas las respuestas comprimidas automáticamente
   - Reduce el tamaño de transferencia en ~70-80%
   - Ideal para conexiones lentas

2. **💾 Caching Inteligente**
   - Cache en memoria (SimpleCache) para desarrollo
   - Redis para producción (opcional)
   - ETags para validación de cache del cliente
   - Reduce carga del servidor en ~90%

3. **📊 Base de Datos Optimizada**
   - **8 índices** en columnas clave
   - Write-Ahead Logging (WAL)
   - Cache de 10MB en memoria
   - Consultas optimizadas con JOINs eficientes

4. **⚡ Respuestas Minificadas**
   - JSON sin espacios innecesarios
   - Keys cortos en API v2 ('n' en vez de 'nombre_quiniela')
   - Reduce tamaño de respuestas en ~30-40%

5. **🔄 Multi-threading**
   - 2 workers con 4 threads cada uno
   - Soporta múltiples requests simultáneos
   - Timeout de 60s para requests largos

6. **📱 Endpoints Específicos para Móviles**
   - `/api/v2/*` - Versiones ultra-ligeras
   - Respuestas < 5KB para dispositivos viejos
   - Solo datos esenciales

## 📡 Endpoints Disponibles

### API V1 (Completa)

```
GET /                              # Info de la API
GET /health                        # Health check
GET /api/sorteos                   # Lista de sorteos
GET /api/sorteo/{sorteo_id}        # Todas las quinielas de un sorteo
GET /api/sorteo/{sorteo_id}/{quiniela}  # Una quiniela específica
GET /api/buscar/{numero}           # Buscar número
GET /api/estadisticas              # Estadísticas generales
```

### API V2 (Optimizada)

```
GET /api/v2/sorteo/actual          # Sorteo actual (ultra-ligero)
GET /api/v2/quiniela/{nombre}      # Una quiniela actual
GET /api/v2/sorteo/{id}/mini       # Solo números, sin metadata
GET /api/v2/estadisticas/top       # Top 10 números frecuentes
```

### Admin

```
POST /api/admin/cache/clear        # Limpiar cache (solo dev)
GET  /api/admin/stats              # Estadísticas del servidor
```

## 🔧 Instalación y Desarrollo

### Prerrequisitos

- Python 3.11+
- pip

### Setup Local

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Copiar archivo de configuración
copy .env.example .env

# 3. Asegurar que existe quinielas.db (copiar desde scraper si es necesario)
copy ..\quiniela_scraper\quinielas.db quinielas.db

# 4. Ejecutar servidor
python app_optimized.py
```

El servidor estará disponible en: `http://localhost:5000`

## 📦 Deploy en Render.com (Gratis)

### 1. Preparar el Repositorio

```bash
cd backend
git init
git add .
git commit -m "Backend optimizado v2.0"
git remote add origin https://github.com/TU_USUARIO/quiniela-backend.git
git push -u origin main
```

### 2. Configurar en Render

1. Ve a [render.com](https://render.com) y crea una cuenta
2. Click en "New +" → "Web Service"
3. Conecta tu repositorio de GitHub
4. Configuración:
   - **Name**: `quiniela-api`
   - **Region**: Selecciona el más cercano a tus usuarios
   - **Branch**: `main`
   - **Root Directory**: `backend` (si está en subdirectorio)
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: Dejarlo vacío (usa Procfile automáticamente)
   - **Instance Type**: Free

5. Variables de Entorno (Environment):
   ```
   FLASK_ENV=production
   PORT=10000
   ```

6. Click en "Create Web Service"

### 3. Subir la Base de Datos

Render no persiste archivos, necesitas:

**Opción A: Base de datos en el mismo servicio** (temporal, se borra al redeploy)
- Subir `quinielas.db` al repo
- Agregar al `.gitignore` después del primer deploy

**Opción B: PostgreSQL** (recomendado para producción)
- Crear PostgreSQL database en Render (gratis 90 días)
- Migrar de SQLite a PostgreSQL
- Actualizar `database_optimized.py` para usar PostgreSQL

**Opción C: Render Disk** (permanente, $1/mes por 1GB)
- Agregar "Disk" en configuración del servicio
- Montar en `/data`
- Cambiar `db_path` a `/data/quinielas.db`

### 4. URL de tu API

Tu API estará disponible en:
```
https://quiniela-api.onrender.com
```

## 🔥 Deploy en Railway.app (Alternativa)

1. Ve a [railway.app](https://railway.app)
2. New Project → Deploy from GitHub
3. Selecciona tu repo
4. Variables de entorno:
   ```
   FLASK_ENV=production
   ```
5. ¡Deploy automático!

## 📊 Comparación de Tamaños de Respuesta

### API V1 (Completa):
```json
// /api/sorteo/51749
// Tamaño: ~8KB sin comprimir, ~2KB con GZIP
{
  "success": true,
  "sorteo_id": "51749",
  "total_quinielas": 4,
  "data": [...]
}
```

### API V2 (Ligera):
```json
// /api/v2/sorteo/actual
// Tamaño: ~4KB sin comprimir, ~1KB con GZIP
{
  "success": true,
  "s": "51749",
  "f": "05/12/2025",
  "q": [...]
}
```

### API V2 Mini:
```json
// /api/v2/sorteo/51749/mini
// Tamaño: ~1.5KB sin comprimir, ~400 bytes con GZIP
{
  "success": true,
  "sorteo_id": "51749",
  "quinielas": {
    "ciu": ["7241","8752",...],
    "bue": ["5255","3436",...]
  }
}
```

## 🧪 Testing

### Probar localmente:

```bash
# Health check
curl http://localhost:5000/health

# Sorteo actual (V2)
curl http://localhost:5000/api/v2/sorteo/actual

# Con compresión
curl -H "Accept-Encoding: gzip" http://localhost:5000/api/v2/sorteo/actual

# Con ETag (cache)
curl -H "If-None-Match: abc123" http://localhost:5000/api/v2/sorteo/actual
```

### Testing de performance:

```bash
# Instalar apache bench
sudo apt install apache2-utils  # Linux
brew install httpd  # Mac

# Test de carga
ab -n 1000 -c 10 http://localhost:5000/api/v2/sorteo/actual
```

## 📱 Uso desde App Móvil

### React Native / Flutter / Kotlin:

```javascript
// Ejemplo con fetch (React Native)
const API_BASE = 'https://quiniela-api.onrender.com';

// Obtener sorteo actual
async function getSorteoActual() {
  const response = await fetch(`${API_BASE}/api/v2/sorteo/actual`, {
    headers: {
      'Accept-Encoding': 'gzip',  // Solicitar compresión
      'If-None-Match': cachedETag  // Para cache
    }
  });
  
  if (response.status === 304) {
    // Usar versión cacheada
    return cachedData;
  }
  
  const etag = response.headers.get('ETag');
  const data = await response.json();
  
  // Guardar etag y data para próxima vez
  saveToCache(etag, data);
  
  return data;
}

// Solo una quiniela (más ligero)
async function getQuiniela(nombre) {
  const response = await fetch(`${API_BASE}/api/v2/quiniela/${nombre}`);
  return await response.json();
}
```

## ⚙️ Configuración Avanzada

### Usar Redis para Cache (Producción)

1. Crear Redis en Render o Railway
2. Agregar variable de entorno:
   ```
   REDIS_URL=redis://usuario:password@host:port/0
   ```
3. El backend detectará automáticamente Redis y lo usará

### Configurar CORS para dominios específicos

En `app_optimized.py`, cambiar:
```python
CORS(app, resources={
    r"/api/*": {
        "origins": ["https://miapp.com", "https://www.miapp.com"],
        ...
    }
})
```

### Ajustar tiempos de cache

En cada endpoint, modificar el decorador:
```python
@cached_response(timeout=180)  # 3 minutos
```

## 📈 Monitoreo

### Ver estadísticas del servidor:

```bash
curl https://quiniela-api.onrender.com/api/admin/stats
```

Respuesta:
```json
{
  "success": true,
  "stats": {
    "total_sorteos": 1,
    "total_quinielas": 4,
    "total_numeros": 80,
    "sorteo_reciente": {
      "sorteo_id": "51749",
      "fecha": "05/12/2025"
    },
    "db_size_mb": 0.02
  },
  "cache_type": "RedisCache"
}
```

## 🔐 Seguridad

- CORS configurado
- Rate limiting (preparado para agregar)
- Sin exposición de errores internos en producción
- Validación de parámetros

## 🐛 Troubleshooting

### Error: No module named 'flask'
```bash
pip install -r requirements.txt
```

### Error: database is locked
```bash
# La DB está usando WAL, verifica que no haya múltiples procesos
ps aux | grep python
```

### Cache no funciona
```bash
# Limpiar cache manualmente
curl -X POST http://localhost:5000/api/admin/cache/clear
```

### Respuestas muy grandes
```bash
# Usar endpoints V2 en vez de V1
# V2 usa keys cortos y menos metadata
```

## 📝 TODO / Mejoras Futuras

- [ ] Rate limiting con Flask-Limiter
- [ ] Autenticación con API keys para admin
- [ ] Webhooks para notificar updates
- [ ] Soporte para WebSockets (datos en tiempo real)
- [ ] Migración a PostgreSQL para producción
- [ ] Logs estructurados con ELK stack
- [ ] CDN para assets estáticos
- [ ] GraphQL endpoint (opcional)

## 📞 Soporte

Para problemas o preguntas, revisar los logs en Render/Railway o ejecutar localmente en modo debug.

---

**Backend Optimizado para Performance** ⚡

Diseñado específicamente para dispositivos móviles viejos con conexiones lentas.

