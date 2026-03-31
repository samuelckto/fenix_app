"""
Script de emergencia — resetea la contraseña del admin.
Uso: python reset_password.py
"""
from app import create_app, db
from app.models.usuario import Usuario

app = create_app()

with app.app_context():
    admin = Usuario.query.filter_by(email='admin@fenix.com').first()
    if not admin:
        admin = Usuario(nombre='Administrador', email='admin@fenix.com', rol='admin')
        db.session.add(admin)
    
    nueva = 'Fenix2024!'
    admin.set_password(nueva)
    db.session.commit()
    
    # Verificar que funciona
    ok = admin.check_password(nueva)
    print(f"\n{'✅' if ok else '❌'} Contraseña reseteada: {nueva}")
    print(f"   Usuario: admin@fenix.com")
    print(f"   Verificación bcrypt: {'CORRECTA' if ok else 'FALLIDA'}\n")
