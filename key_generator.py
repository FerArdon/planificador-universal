"""
Generador de claves de licencia — USO EXCLUSIVO DEL DESARROLLADOR.
NO incluir en el paquete de distribución.

Uso:
  python key_generator.py                     → genera 1 clave (NO la registra en el servidor)
  python key_generator.py 10                   → genera 10 claves
  python key_generator.py 10 --register        → genera y registra en el servidor de licencias
  python key_generator.py 10 --register --max-devices 2  → máx. 2 equipos por clave
  python key_generator.py --test               → valida que las claves generadas son correctas
"""
import sys
from license_manager import generate_license, validate_license
import license_server_admin


def main():
    args = sys.argv[1:]

    if "--test" in args:
        print("\nTest de validación:")
        for _ in range(5):
            key = generate_license()
            valid = validate_license(key)
            status = "OK" if valid else "FALLO"
            print(f"  [{status}] {key}")

        print("\nTest de claves inválidas:")
        invalidas = [
            "PLANI-000000-000000-000000-000000",
            "PLANI-AAAAAA-BBBBBB-CCCCCC-DDDDDD",
            "clave-incorrecta",
            "",
        ]
        for k in invalidas:
            valid = validate_license(k)
            status = "FALLO (debería ser inválida)" if valid else "OK (rechazada correctamente)"
            print(f"  [{status}] '{k}'")
        return

    registrar = "--register" in args
    max_devices = 1

    # Se consumen los flags y su valor asociado (--max-devices N) explícitamente,
    # dejando solo los argumentos posicionales reales (ej. la cantidad).
    posicionales = []
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--max-devices":
            try:
                max_devices = max(1, int(args[i + 1]))
            except (IndexError, ValueError):
                print("Uso: --max-devices <numero>")
                sys.exit(1)
            i += 2
            continue
        if arg == "--register":
            i += 1
            continue
        posicionales.append(arg)
        i += 1

    cantidad = 1
    if posicionales:
        try:
            cantidad = int(posicionales[0])
        except ValueError:
            print(f"Uso: python key_generator.py [cantidad] [--register] [--max-devices N]")
            sys.exit(1)

    if registrar and not license_server_admin.is_configured():
        print("[AVISO] --register pedido, pero license_server_admin.py no está configurado todavía.")
        print("  Las claves se generarán igual, pero NO se registrarán en el servidor.\n")
        registrar = False

    print(f"\nClaves de licencia generadas ({cantidad}):\n")
    for i in range(cantidad):
        key = generate_license()
        estado = ""
        if registrar:
            try:
                ok = license_server_admin.register_license(key, max_devices=max_devices)
                estado = "  [registrada]" if ok else "  [FALLÓ registro]"
            except Exception as ex:
                estado = f"  [FALLÓ registro: {ex}]"
        print(f"  {i+1:3}. {key}{estado}")
    print()


if __name__ == "__main__":
    main()
    input("\nPresiona Enter para cerrar...")
