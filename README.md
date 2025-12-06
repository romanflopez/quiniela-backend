# 🎲 Backend API - Quinielas

Backend REST API para la aplicación de Quinielas de Argentina.

## 🚀 Inicio Rápido

### Desarrollo Local

```bash
# Instalar dependencias
pip install -r requirements.txt

# Ejecutar servidor
python app.py

# La API estará en http://localhost:5000
```

### Probar API

```bash
# Health check
curl http://localhost:5000/health

# Obtener sorteos
curl http://localhost:5000/api/sorteos

# Obtener sorteo específico
curl http://localhost:5000/api/sorteo/51749

# Obtener quiniela específica
curl http://localhost:5000/api/sorteo/51749/Ciudad

# Buscar número
curl http://localhost:5000/api/buscar/7241
```

## 📡 Endpoints Disponibles

### GET /
Información general de la API

### GET /health
Health check del servidor

### GET /api/sorteos?limite=20
Lista de sorteos disponibles
- **Parámetros**: `limite` (opcional, default: 20)
- **Respuesta**: Array de sorteos

### GET /api/sorteo/{sorteo_id}
Todas las quinielas de un sorteo
- **Parámetros**: `sorteo_id` (requerido)
- **Respuesta**: Array de quinielas con sus números

### GET /api/sorteo/{sorteo_id}/{quiniela}
Una quiniela específica
- **Parámetros**: `sorteo_id`, `quiniela` (Ciudad, Buenos Aires, etc.)
- **Respuesta**: Datos de la quiniela

### GET /api/buscar/{numero}?sorteo_id={sorteo_id}
Buscar un número
- **Parámetros**: `numero` (requerido), `sorteo_id` (opcional)
- **Respuesta**: Dónde salió ese número

### GET /api/estadisticas?quiniela={nombre}
Números más frecuentes
- **Parámetros**: `quiniela` (opcional)
- **Respuesta**: Top 20 números más frecuentes

### POST /webhook/actualizar
Webhook para actualización automática
- Llamado por GitHub Actions cuando hay nuevos datos

## 📦 Deploy en Render.com

### 1. Subir a GitHub

```bash
cd backend
git init
git add .
git commit -m "Initial backend"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/quiniela-backend.git
git push -u origin main
```

### 2. Configurar en Render

1. Ve a [render.com](https://render.com)
2. New → Web Service
3. Conecta tu repositorio de GitHub
4. Configuración:
   - **Name**: quiniela-api
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Environment**: Python 3
5. ¡Deploy!

Tu API estará en: `https://quiniela-api.onrender.com`

## 🗄️ Base de Datos

La API usa SQLite (`quinielas.db`) con 3 tablas:

### sorteos
- sorteo_id (TEXT)
- fecha (TEXT)
- fecha_scraping (TEXT)

### quinielas
- sorteo_id (TEXT)
- nombre (TEXT): Ciudad, Buenos Aires, Santa Fe, Córdoba, Entre Ríos
- modalidad (TEXT): PREVIA, PRIMERA, MATUTINA, VESPERTINA, NOCTURNA
- letras (TEXT): Solo Ciudad tiene letras (4 letras)

### numeros
- quiniela_id (INTEGER)
- posicion (TEXT): 01-20
- numero (TEXT): 4 dígitos (0000-9999)

## 📊 Ejemplo de Respuesta

```json
{
  "success": true,
  "sorteo_id": "51749",
  "data": [
    {
      "nombre_quiniela": "Ciudad",
      "sorteo_id": "51749",
      "modalidad": "VESPERTINA",
      "letras": "CHHR",
      "numeros": [
        {"posicion": "01", "numero": "7241"},
        {"posicion": "02", "numero": "8752"},
        ...
      ],
      "cantidad_numeros": 20
    }
  ]
}
```

## 🔧 Configuración

Variables de entorno (opcional):

- `PORT`: Puerto del servidor (default: 5000)
- `DEBUG`: Modo debug (default: False)
- `FIREBASE_SERVER_KEY`: Para notificaciones push

## 📝 Archivos del Proyecto

```
backend/
├── app.py              # API principal
├── database.py         # Manejo de base de datos
├── requirements.txt    # Dependencias Python
├── Procfile           # Configuración Render
├── runtime.txt        # Versión Python
├── quinielas.db       # Base de datos SQLite
└── README.md          # Este archivo
```

## 🚨 Troubleshooting

### Error: Base de datos no encontrada
Si la DB no existe, se crea automáticamente con la estructura vacía.
Copia `quinielas.db` desde el scraper o usa el endpoint webhook para poblarlo.

### Error: CORS
Ya está configurado con `flask-cors` para permitir requests desde cualquier origen.

### Error en Deploy
Verifica que:
1. `requirements.txt` esté correcto
2. `Procfile` use `gunicorn app:app`
3. `quinielas.db` esté en el repo

## 🔄 Actualización Automática

Para actualizar la DB automáticamente, configura GitHub Actions:

```yaml
# .github/workflows/actualizar.yml
- name: Update Backend
  run: |
    curl -X POST https://tu-api.onrender.com/webhook/actualizar \
      -H "Content-Type: application/json"
```

## 📞 Testing

```bash
# Test local
python app.py

# En otro terminal
curl http://localhost:5000/api/sorteos

# Debe devolver JSON con sorteos
```

## 🎯 Próximos Pasos

1. ✅ Backend funcionando
2. ⏰ Configurar scraper automático (GitHub Actions)
3. 📱 Conectar app Flutter/React Native
4. 🔔 Agregar notificaciones push (Firebase)
5. 📊 Agregar más endpoints según necesidad

---

**API Lista para Producción** ✅



