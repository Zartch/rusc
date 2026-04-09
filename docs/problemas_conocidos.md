# Problemas Conocidos y Deuda Técnica

## Deuda Técnica

### DEBT-001 — Django 1.8 (EOL)
**Severidad:** Alta  
**Descripción:** El proyecto usa Django 1.8.6, cuyo soporte terminó en 2018. No recibe parches de seguridad.  
**Impacto:** Vulnerabilidades de seguridad sin parchear en producción. API incompatible con Django moderno.  
**Acción requerida:** Planificar migración a Django 3.2 LTS o 4.2 LTS.

### DEBT-002 — SECRET_KEY en settings.py
**Severidad:** Alta  
**Descripción:** La clave secreta y las credenciales de reCAPTCHA están hardcodeadas en `rusc/settings.py`.  
**Impacto:** Si el repositorio es público o se comparte, las credenciales quedan expuestas.  
**Acción requerida:** Mover a variables de entorno o archivo `.env` (no versionado).

### DEBT-003 — Credenciales SMTP en settings.py
**Severidad:** Alta  
**Descripción:** Usuario y contraseña de Gmail hardcodeados en `rusc/settings.py`.  
**Impacto:** Misma exposición que DEBT-002.  
**Acción requerida:** Variables de entorno.

### DEBT-004 — SQLite en producción
**Severidad:** Media  
**Descripción:** La base de datos es SQLite3, no apta para acceso concurrente o volumen de datos real.  
**Acción requerida:** Migrar a PostgreSQL antes de despliegue en producción.

### DEBT-005 — DEBUG=True en settings.py
**Severidad:** Media  
**Descripción:** `DEBUG = True` está fijo en settings. En producción expone trazas de error completas.  
**Acción requerida:** Separar configuración dev/prod (settings divididos o variable de entorno).

### DEBT-006 — rerank.py como proceso manual
**Severidad:** Baja  
**Descripción:** El proceso de recálculo de ranking debe lanzarse manualmente (`nohup python rerank.py &`). No hay gestión de proceso ni reinicio automático.  
**Acción requerida:** Integrar con `supervisor`, `systemd` o similar en producción.

## Bugs Activos

> Añadir bugs aquí según se descubran. Formato:
> ### BUG-NNN — Título
> **Módulo:** xarxa/post  
> **Descripción:** ...  
> **Reproducción:** ...  
> **Estado:** Abierto / En investigación / Bloqueado por X
