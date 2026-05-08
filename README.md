# Backend - Verificador de Facturas

API en Python/FastAPI para extraer datos de PDFs y QRs de facturas ARCA/AFIP.

## Deploy en Railway (gratis)

1. Crear cuenta en https://railway.app
2. New Project → Deploy from GitHub
3. Subir esta carpeta a un repo de GitHub
4. En Railway agregar variable de entorno:
   - ANTHROPIC_API_KEY = tu_clave_de_anthropic
5. Railway detecta el Procfile y despliega automáticamente
6. Copiar la URL que te da Railway (ej: https://backend-facturas.up.railway.app)
7. Pegar esa URL en la app frontend

## Endpoints

- POST /extraer-pdf — recibe PDF, devuelve datos de la factura
- POST /leer-qr — recibe imagen, lee el QR y devuelve datos
- GET / — health check
