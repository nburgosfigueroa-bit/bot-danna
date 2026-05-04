# 🐕 Bot Danna - Gestor de Usuarios Telegram

Bot inteligente para gestionar usuarios, roles y auditoría en Telegram, conectado a Supabase.

## 📋 Requisitos Previos

- Python 3.8+
- Cuenta en Supabase (https://supabase.com)
- Bot de Telegram (crear con @BotFather)
- Git instalado

## 🚀 Instalación Rápida

### 1. Clona o descarga el proyecto
```bash
git clone https://github.com/tu_usuario/bot-danna.git
cd bot-danna
```

### 2. Crea el archivo `.env` en tu PC

Copia el contenido de `.env.example` y crea un nuevo archivo `.env`:

```
TELEGRAM_TOKEN=8743660058:AAGttou2BX6gJxW3IY0pxBtXsn3JJ1t1P4Q
SUPABASE_URL=https://jwdcpiylogkbaiwqnopa.supabase.co
SUPABASE_ANON_KEY=sb_publishable_F78dugx_MUaYAeP1xYakEg_fF9oWiaj
```

⚠️ **NUNCA subas este archivo a GitHub** (el `.gitignore` lo protege)

### 3. Instala las dependencias

```bash
pip install -r requirements.txt
```

### 4. Crea las tablas en Supabase

Ve a https://app.supabase.com → Tu proyecto → SQL Editor y ejecuta:

```sql
-- Tabla de usuarios
CREATE TABLE dana_usuarios (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT UNIQUE NOT NULL,
  username TEXT,
  rol TEXT NOT NULL CHECK (rol IN ('admin', 'dev_senior', 'dev_junior')),
  fecha_creacion TIMESTAMP DEFAULT NOW(),
  activo BOOLEAN DEFAULT TRUE
);

-- Tabla de logs/auditoría
CREATE TABLE dana_logs (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT NOT NULL,
  username TEXT,
  comando TEXT NOT NULL,
  detalles TEXT,
  status TEXT,
  timestamp TIMESTAMP DEFAULT NOW()
);

-- Índices para búsquedas rápidas
CREATE INDEX idx_dana_usuarios_user_id ON dana_usuarios(user_id);
CREATE INDEX idx_dana_logs_user_id ON dana_logs(user_id);
CREATE INDEX idx_dana_logs_timestamp ON dana_logs(timestamp);
```

### 5. Ejecuta el bot

```bash
python bot_dana.py
```

Deberías ver:
```
2024-05-04 10:30:15,123 - __main__ - INFO - Iniciando Bot Danna...
2024-05-04 10:30:15,456 - __main__ - INFO - Bot Danna corriendo... presiona Ctrl+C para detener
```

## 📱 Cómo Usar

### Para Admin (Nicolás - user_id: 7570909402)

```
/start         - Inicia sesión
/help          - Ver comandos
/adduser 123456789 dev_senior - Agregar usuario con rol
/listar        - Ver todos los usuarios
/stats         - Ver estadísticas
```

### Para Otros Usuarios

```
/start         - Inicia sesión
/help          - Ver disponibilidad
```

## 🔐 Características de Seguridad

✅ Solo el admin (Nicolás) puede usar `/adduser`
✅ Roles permitidos: admin, dev_senior, dev_junior
✅ Todas las acciones se registran en `dana_logs`
✅ Bloquea operaciones peligrosas (deploy, borrar repos, etc.)
✅ Credenciales protegidas con `.env` y `.gitignore`

## 📊 Tablas en Supabase

### `dana_usuarios`
| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | BIGSERIAL | ID único |
| user_id | BIGINT | ID de usuario Telegram |
| username | TEXT | Username Telegram |
| rol | TEXT | admin / dev_senior / dev_junior |
| fecha_creacion | TIMESTAMP | Cuándo se registró |
| activo | BOOLEAN | Si está activo |

### `dana_logs`
| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | BIGSERIAL | ID único |
| user_id | BIGINT | Quién ejecutó |
| username | TEXT | Usuario Telegram |
| comando | TEXT | Qué comando ejecutó |
| detalles | TEXT | Detalles adicionales |
| status | TEXT | éxito / error |
| timestamp | TIMESTAMP | Cuándo ocurrió |

## 🐛 Troubleshooting

### Error: "ModuleNotFoundError: No module named 'telegram'"
```bash
pip install -r requirements.txt
```

### Error: "TELEGRAM_TOKEN not found"
- Verifica que el archivo `.env` existe en la misma carpeta que `bot_dana.py`
- Asegúrate de haber generado un nuevo token con @BotFather

### Error: "Connection to Supabase failed"
- Verifica que `SUPABASE_URL` y `SUPABASE_ANON_KEY` son correctos
- Comprueba que las tablas existen en Supabase

## 📝 Próximas Mejoras

- [ ] Comando `/removeuser`
- [ ] Comando `/edituser`
- [ ] Notificaciones por email
- [ ] Panel web para admin
- [ ] Exportar logs a CSV

## 📄 Licencia

MIT

---

**Creado por:** Nicolás Burgos Figueroa  
**Última actualización:** 2024-05-04
