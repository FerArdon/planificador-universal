from database import Logro, LogroUsuario, User, get_session
import datetime

class GamificationService:
    @staticmethod
    def add_xp(user_id, amount):
        db = get_session()
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            user.xp += amount
            # Level up logic: Level = 1 + sqrt(xp/100)
            import math
            new_level = int(1 + math.sqrt(user.xp / 100))
            if new_level > user.level:
                user.level = new_level
                # Could trigger a notification here
            db.commit()
            return user.level, user.xp
        return None, None

    @staticmethod
    def check_achievements(user_id):
        db = get_session()
        user = db.query(User).filter(User.id == user_id).first()
        if not user: return []

        newly_unlocked = []
        
        # 1. Check "Madrugador" (Mock: check if user has entries before 6am)
        # 2. Check "Racha de Fuego"
        # 3. Check "Maestro del Ahorro"
        # 4. Check "Escritor Prolífico"
        
        # This is a complex check that would query Tarea, Finanza, Diario, etc.
        # For now, let's implement a generic unlocker called by other services
        return newly_unlocked

    @staticmethod
    def unlock_achievement(user_id, code):
        db = get_session()
        logro = db.query(Logro).filter(Logro.codigo == code).first()
        if not logro: return False
        
        # Check if already unlocked
        exists = db.query(LogroUsuario).filter(
            LogroUsuario.user_id == user_id, 
            LogroUsuario.logro_id == logro.id
        ).first()
        
        if not exists:
            new_unlock = LogroUsuario(user_id=user_id, logro_id=logro.id)
            db.add(new_unlock)
            
            # Add reward XP
            user = db.query(User).filter(User.id == user_id).first()
            user.xp += logro.xp_recompensa
            
            db.commit()
            return True
        return False

    @staticmethod
    def initialize_achievements():
        db = get_session()
        achievements = [
            ("madrugador", "🌅 Madrugador", "Despierta antes de 6am por 7 días", "wb_sunny", 500),
            ("racha_fuego", "🔥 Racha de Fuego", "30 días seguidos usando la app", "local_fire_department", 1000),
            ("maestro_ahorro", "💰 Maestro del Ahorro", "Ahorra $1000 en un mes", "savings", 750),
            ("escritor_prolifico", "✍️ Escritor Prolífico", "100 entradas de diario", "history_edu", 800),
            ("pomodoro_master", "🍅 Maestro Pomodoro", "Completa 50 pomodoros", "timer", 600),
            ("hidratado", "💧 Hidratación Perfecta", "Bebe 8 vasos de agua al día", "water_drop", 400),
            ("ninja_tareas", "🥷 Ninja de Tareas", "Completa 10 tareas en un solo día", "task_alt", 500),
            ("arquitecto", "🏗️ Arquitecto de Vida", "Completa una Rueda de la Vida", "architecture", 300),
            ("social", "🤝 Ser Social", "Agenda 5 eventos sociales", "groups", 200),
            ("zen", "🧘 Maestro Zen", "Completa 10 reflexiones profundas", "self_improvement", 450),
            ("inversionista", "📈 Inversionista", "Registra tu primer activo", "trending_up", 350),
            ("lector", "📚 Lector Ávido", "Registra 5 notas sobre libros", "menu_book", 300),
            ("atleta", "🏃 Corredor", "Registra 10 días de ejercicio", "directions_run", 500),
            ("finanzas_pro", "💳 Finanzas Bajo Control", "No excedas tu presupuesto en el mes", "credit_card", 700),
            ("notambulo", "🌙 Búho Nocturno", "Trabaja en un pomodoro después de medianoche", "nights_stay", 250),
            ("limpieza", "🧹 Mente Limpia", "Borra 50 tareas completadas", "cleaning_services", 150),
            ("decidido", "🎯 Enfocado", "No falles ningún hábito en 3 días", "bolt", 400),
            ("explorador", "🧭 Explorador UI", "Visita todas las vistas de la app", "explore", 100),
            ("veterano", "🎖️ Veterano", "Usa la app por 100 días", "workspace_premium", 2000),
            ("mentor", "🎓 Mentor", "Alcanza el Nivel 10", "school", 1500),
            ("diamante", "💎 Voluntad de Diamante", "Racha de 100 días", "diamond", 3000),
            ("ahorrador_bronce", "🥉 Ahorrador Bronce", "Ahorra tus primeros $100", "payments", 100),
            ("ahorrador_plata", "🥈 Ahorrador Plata", "Ahorra $500", "payments", 300),
            ("ahorrador_oro", "🥇 Ahorrador Oro", "Ahorra $5000", "auto_graph", 1500),
            ("productivo_1", "📉 Productivo I", "Completa 100 tareas totales", "leaderboard", 1000),
            ("productivo_2", "📊 Productivo II", "Completa 500 tareas totales", "assessment", 2500),
            ("diario_1", "📝 Diario I", "10 entradas de diario", "edit_note", 200),
            ("diario_2", "🖋️ Diario II", "50 entradas de diario", "fountain_pen", 500),
            ("agua_1", "⛲ Fuente de Vida", "7 días seguidos de hidratación", "opacity", 300),
            ("sueño_1", "🛌 Descanso Real", "7 días con 8+ horas de sueño", "airline_seat_individual_suite", 350),
            ("planner_pro", "📅 Master Planner", "Agregado 50 eventos en calendario", "event_available", 600),
        ]
        
        for code, name, desc, icon, xp in achievements:
            if not db.query(Logro).filter(Logro.codigo == code).first():
                new_l = Logro(codigo=code, nombre=name, descripcion=desc, icono=icon, xp_recompensa=xp)
                db.add(new_l)
        db.commit()
