import os
import logging
from datetime import datetime
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler
from supabase import create_client, Client

# Cargar variables de entorno
load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY")

# Admin ID (solo Nicolás puede usar /adduser)
ADMIN_ID = 7570909402

# Inicializar logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Inicializar Supabase
supabase: Client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)

# ============================================================================
# FUNCIONES DE BASE DE DATOS
# ============================================================================

def crear_tablas():
    """Crea las tablas necesarias en Supabase si no existen"""
    try:
        # Crear tabla dana_usuarios
        supabase.table("dana_usuarios").select("*").limit(1).execute()
        logger.info("Tabla dana_usuarios existe")
    except:
        logger.info("Creando tabla dana_usuarios...")
        # La tabla se crea manualmente en Supabase si no existe

    try:
        # Crear tabla dana_logs
        supabase.table("dana_logs").select("*").limit(1).execute()
        logger.info("Tabla dana_logs existe")
    except:
        logger.info("Creando tabla dana_logs...")
        # La tabla se crea manualmente en Supabase si no existe

def registrar_log(user_id: int, username: str, comando: str, detalles: str, status: str = "éxito"):
    """Registra cada acción en dana_logs"""
    try:
        supabase.table("dana_logs").insert({
            "user_id": user_id,
            "username": username or "sin_username",
            "comando": comando,
            "detalles": detalles,
            "status": status,
            "timestamp": datetime.utcnow().isoformat()
        }).execute()
    except Exception as e:
        logger.error(f"Error registrando log: {e}")

def usuario_existe(user_id: int) -> bool:
    """Verifica si un usuario está registrado"""
    try:
        response = supabase.table("dana_usuarios").select("*").eq("user_id", user_id).execute()
        return len(response.data) > 0
    except Exception as e:
        logger.error(f"Error verificando usuario: {e}")
        return False

def obtener_rol(user_id: int) -> str:
    """Obtiene el rol de un usuario"""
    try:
        response = supabase.table("dana_usuarios").select("rol").eq("user_id", user_id).execute()
        if response.data:
            return response.data[0]["rol"]
        return None
    except Exception as e:
        logger.error(f"Error obteniendo rol: {e}")
        return None

def agregar_usuario(user_id: int, username: str, rol: str):
    """Agrega un nuevo usuario a dana_usuarios"""
    try:
        supabase.table("dana_usuarios").insert({
            "user_id": user_id,
            "username": username or "sin_username",
            "rol": rol,
            "fecha_creacion": datetime.utcnow().isoformat(),
            "activo": True
        }).execute()
        return True
    except Exception as e:
        logger.error(f"Error agregando usuario: {e}")
        return False

def listar_usuarios():
    """Lista todos los usuarios"""
    try:
        response = supabase.table("dana_usuarios").select("*").execute()
        return response.data
    except Exception as e:
        logger.error(f"Error listando usuarios: {e}")
        return []

# ============================================================================
# COMANDOS DEL BOT
# ============================================================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando /start - Saludo inicial"""
    user = update.effective_user
    user_id = user.id
    username = user.username or f"usuario_{user_id}"
    
    # Registrar en logs
    registrar_log(user_id, username, "/start", f"Usuario {username} inició sesión")
    
    # Verificar si está registrado
    if usuario_existe(user_id):
        rol = obtener_rol(user_id)
        mensaje = f"¡Hola {user.first_name}! 🐕\n\nYa estás registrado como *{rol}*.\n\nUsa /help para ver los comandos disponibles."
    else:
        mensaje = f"¡Hola {user.first_name}! 👋\n\nNo estás registrado aún. Solo el admin puede agregarte.\n\nUsa /help para más info."
    
    await update.message.reply_text(mensaje, parse_mode="Markdown")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando /help - Muestra los comandos disponibles"""
    user = update.effective_user
    user_id = user.id
    username = user.username or f"usuario_{user_id}"
    
    registrar_log(user_id, username, "/help", "Consultó ayuda")
    
    # Verificar rol
    rol = obtener_rol(user_id)
    
    if user_id == ADMIN_ID:
        mensaje = """
🐕 *BOT DANNA - COMANDOS ADMIN*

*Admin (solo Nicolás):*
/adduser <user_id> <rol> - Agregar usuario (roles: admin, dev_senior, dev_junior)
/listar - Ver todos los usuarios registrados
/help - Ver esta ayuda
/stats - Ver estadísticas

*Bloqueado:*
❌ Deploy a producción
❌ Borrar repositorios
❌ Borrar base de datos

Cualquier acción se registra en los logs.
        """
    else:
        mensaje = """
🐕 *BOT DANNA - COMANDOS USUARIO*

*Disponible:*
/start - Iniciar sesión
/help - Ver esta ayuda

Solo admins pueden agregar usuarios.
        """
    
    await update.message.reply_text(mensaje, parse_mode="Markdown")

async def adduser(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando /adduser - Agregar usuario (SOLO ADMIN)"""
    user = update.effective_user
    user_id = user.id
    username = user.username or f"usuario_{user_id}"
    
    # Verificar que es admin
    if user_id != ADMIN_ID:
        registrar_log(user_id, username, "/adduser", "Intento no autorizado", status="error")
        await update.message.reply_text("❌ No tienes permiso para usar este comando.", parse_mode="Markdown")
        return
    
    # Verificar argumentos
    if len(context.args) < 2:
        await update.message.reply_text(
            "❌ Uso: /adduser <user_id> <rol>\n\nRoles: admin, dev_senior, dev_junior",
            parse_mode="Markdown"
        )
        return
    
    try:
        nuevo_user_id = int(context.args[0])
        rol = context.args[1].lower()
    except ValueError:
        await update.message.reply_text("❌ El user_id debe ser un número.", parse_mode="Markdown")
        return
    
    # Validar rol
    roles_validos = ["admin", "dev_senior", "dev_junior"]
    if rol not in roles_validos:
        await update.message.reply_text(
            f"❌ Rol inválido. Roles válidos: {', '.join(roles_validos)}",
            parse_mode="Markdown"
        )
        return
    
    # Verificar si ya existe
    if usuario_existe(nuevo_user_id):
        registrar_log(user_id, username, "/adduser", f"Intento agregar usuario existente {nuevo_user_id}", status="error")
        await update.message.reply_text("⚠️ Este usuario ya está registrado.", parse_mode="Markdown")
        return
    
    # Agregar usuario
    if agregar_usuario(nuevo_user_id, f"usuario_{nuevo_user_id}", rol):
        registrar_log(user_id, username, "/adduser", f"Usuario {nuevo_user_id} agregado como {rol}", status="éxito")
        await update.message.reply_text(
            f"✅ Usuario {nuevo_user_id} agregado como *{rol}*",
            parse_mode="Markdown"
        )
    else:
        registrar_log(user_id, username, "/adduser", f"Error al agregar usuario {nuevo_user_id}", status="error")
        await update.message.reply_text("❌ Error al agregar el usuario.", parse_mode="Markdown")

async def listar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando /listar - Ver todos los usuarios (SOLO ADMIN)"""
    user = update.effective_user
    user_id = user.id
    username = user.username or f"usuario_{user_id}"
    
    # Verificar que es admin
    if user_id != ADMIN_ID:
        registrar_log(user_id, username, "/listar", "Intento no autorizado", status="error")
        await update.message.reply_text("❌ No tienes permiso para usar este comando.", parse_mode="Markdown")
        return
    
    usuarios = listar_usuarios()
    registrar_log(user_id, username, "/listar", f"Consultó {len(usuarios)} usuarios")
    
    if not usuarios:
        await update.message.reply_text("📭 No hay usuarios registrados.", parse_mode="Markdown")
        return
    
    mensaje = "👥 *USUARIOS REGISTRADOS:*\n\n"
    for u in usuarios:
        mensaje += f"🔹 ID: {u['user_id']} | Usuario: {u['username']} | Rol: *{u['rol']}*\n"
    
    await update.message.reply_text(mensaje, parse_mode="Markdown")

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando /stats - Ver estadísticas (SOLO ADMIN)"""
    user = update.effective_user
    user_id = user.id
    username = user.username or f"usuario_{user_id}"
    
    # Verificar que es admin
    if user_id != ADMIN_ID:
        registrar_log(user_id, username, "/stats", "Intento no autorizado", status="error")
        await update.message.reply_text("❌ No tienes permiso para usar este comando.", parse_mode="Markdown")
        return
    
    try:
        usuarios = listar_usuarios()
        logs = supabase.table("dana_logs").select("*").execute().data
        
        registrar_log(user_id, username, "/stats", f"Consultó estadísticas")
        
        mensaje = f"""
📊 *ESTADÍSTICAS DANNA*

👥 Usuarios registrados: {len(usuarios)}
📝 Total de logs: {len(logs)}

*Usuarios por rol:*
"""
        
        roles = {}
        for u in usuarios:
            rol = u['rol']
            roles[rol] = roles.get(rol, 0) + 1
        
        for rol, count in roles.items():
            mensaje += f"  • {rol}: {count}\n"
        
        await update.message.reply_text(mensaje, parse_mode="Markdown")
    except Exception as e:
        logger.error(f"Error en stats: {e}")
        await update.message.reply_text("❌ Error al obtener estadísticas.", parse_mode="Markdown")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Maneja mensajes normales"""
    user = update.effective_user
    user_id = user.id
    username = user.username or f"usuario_{user_id}"
    
    # Registrar mensaje
    registrar_log(user_id, username, "mensaje", update.message.text[:100])
    
    # Respuesta amigable
    await update.message.reply_text(
        "🐕 Soy Danna, tu asistente. Usa /help para ver los comandos disponibles.",
        parse_mode="Markdown"
    )

# ============================================================================
# MAIN
# ============================================================================

def main():
    """Inicia el bot"""
    logger.info("Iniciando Bot Danna...")
    
    # Crear aplicación
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    
    # Crear tablas
    crear_tablas()
    
    # Handlers de comandos
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("adduser", adduser))
    app.add_handler(CommandHandler("listar", listar))
    app.add_handler(CommandHandler("stats", stats))
    
    # Handler para mensajes normales
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Iniciar bot
    logger.info("Bot Danna corriendo... presiona Ctrl+C para detener")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
