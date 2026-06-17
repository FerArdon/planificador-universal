"""
Generador de claves de licencia — USO EXCLUSIVO DEL DESARROLLADOR.
NO incluir en el paquete de distribución.

Uso:
  python key_generator.py           → genera 1 clave
  python key_generator.py 10        → genera 10 claves
  python key_generator.py --test    → valida que las claves generadas son correctas
"""
import sys
from license_manager import generate_license, validate_license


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

    cantidad = 1
    if args:
        try:
            cantidad = int(args[0])
        except ValueError:
            print(f"Uso: python key_generator.py [cantidad]")
            sys.exit(1)

    print(f"\nClaves de licencia generadas ({cantidad}):\n")
    for i in range(cantidad):
        key = generate_license()
        print(f"  {i+1:3}. {key}")
    print()


if __name__ == "__main__":
    main()
    input("\nPresiona Enter para cerrar...")
