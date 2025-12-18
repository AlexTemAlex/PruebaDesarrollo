import time
from browser import Browser
from instagram import Instagram
from persistencia import Persistencia
import pandas as pd
from pathlib import Path

BASE_URL = Path(__file__).parent

def menu():
    print("\n===== SCRAPER MENU =====")
    print("1 Scraping Instagram")
    print("0 Salir")
    return input("Selecciona una opción: ")

def scraping_instagram():
    
    user = input("Ingrese el usuario @: ")
    limite_seguidores = int(input("Ingrese el limite de seguidores: "))
    URL = f"https://www.instagram.com/{user}/"
    COOKIES = "WebScrapingV2/cookies.json"

    browser = Browser(COOKIES, headless=True)
    page = browser.start()

    ig = Instagram(page)
    ig.abrir_perfil(URL)

    followers = ig.obtener_followers(max_scrolls=20, max_followers=limite_seguidores)

    results = []

    for i, username in enumerate(followers, start=1):
        print(f"➡️ [{i}/{len(followers)}] Analizando {username}")
        try:
            info = ig.get_user_info(username)
            results.append(info)
            Persistencia.guardar_json(BASE_URL/"followers_detailed.json", results)
            time.sleep(1)
        except Exception as e:
            print(f"❌ Error con {username}: {e}")

    browser.close()
    
    df = pd.DataFrame(followers, columns=["username"])
    df.to_excel(BASE_URL/"usuarios_instagram_detalles.xlsx", index=False)
    df1 = pd.read_json(BASE_URL/"followers.json")
    df1.to_excel(BASE_URL/"usuarios_instagram.xlsx", index=False)
    print(f"✅ Proceso finalizado ({len(results)} usuarios)")

def main():
    opcion = menu()

    if opcion == "0":
        return

    if opcion == "1":
        scraping_instagram()
    else:
        print("❌ Opción inválida")

if __name__ == "__main__":
    main()