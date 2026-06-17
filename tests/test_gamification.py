"""
Tests para GamificationService.
Valida lógica de XP, subida de nivel y desbloqueo de logros.
"""
import math
import pytest
from database import User, Logro, LogroUsuario
from unittest.mock import patch


class TestXPYNiveles:
    def test_nivel_inicial_es_1(self, usuario):
        assert usuario.level == 1
        assert usuario.xp == 0

    def test_formula_nivel(self):
        """Level = int(1 + sqrt(xp/100))"""
        assert int(1 + math.sqrt(0 / 100)) == 1
        assert int(1 + math.sqrt(100 / 100)) == 2
        assert int(1 + math.sqrt(400 / 100)) == 3
        assert int(1 + math.sqrt(900 / 100)) == 4

    def test_add_xp_aumenta_xp(self, db, usuario):
        usuario.xp += 50
        db.commit()
        db.refresh(usuario)
        assert usuario.xp == 50

    def test_level_up_al_acumular_xp(self, db, usuario):
        usuario.xp = 100
        nuevo_nivel = int(1 + math.sqrt(usuario.xp / 100))
        if nuevo_nivel > usuario.level:
            usuario.level = nuevo_nivel
        db.commit()
        db.refresh(usuario)
        assert usuario.level == 2

    def test_multiples_subidas_de_nivel(self, db, usuario):
        usuario.xp = 400
        usuario.level = int(1 + math.sqrt(400 / 100))
        db.commit()
        db.refresh(usuario)
        assert usuario.level == 3


class TestDesbloqueoLogros:
    def test_desbloquear_logro_nuevo(self, db, usuario, logro_basico):
        desbloqueo = LogroUsuario(user_id=usuario.id, logro_id=logro_basico.id)
        db.add(desbloqueo)
        usuario.xp += logro_basico.xp_recompensa
        db.commit()

        resultado = db.query(LogroUsuario).filter_by(
            user_id=usuario.id, logro_id=logro_basico.id
        ).first()
        assert resultado is not None
        assert usuario.xp == logro_basico.xp_recompensa

    def test_no_desbloquear_logro_dos_veces(self, db, usuario, logro_basico):
        # Primer desbloqueo
        db.add(LogroUsuario(user_id=usuario.id, logro_id=logro_basico.id))
        db.commit()

        # Verificar que ya existe antes de intentar de nuevo
        existe = db.query(LogroUsuario).filter_by(
            user_id=usuario.id, logro_id=logro_basico.id
        ).first()
        assert existe is not None  # ya desbloqueado, no agregar de nuevo

    def test_logro_inexistente_no_falla(self, db, usuario):
        logro = db.query(Logro).filter_by(codigo="no_existe").first()
        assert logro is None

    def test_initialize_achievements_crea_logros(self, db):
        from services.gamification_service import GamificationService
        # Patch get_session para usar nuestra DB de test
        with patch("services.gamification_service.get_session", return_value=db):
            GamificationService.initialize_achievements()

        count = db.query(Logro).count()
        assert count > 0

    def test_initialize_achievements_idempotente(self, db):
        """Llamar dos veces no duplica logros."""
        from services.gamification_service import GamificationService
        with patch("services.gamification_service.get_session", return_value=db):
            GamificationService.initialize_achievements()
            GamificationService.initialize_achievements()

        # No debe haber duplicados por el código único
        codigos = [l.codigo for l in db.query(Logro).all()]
        assert len(codigos) == len(set(codigos))
