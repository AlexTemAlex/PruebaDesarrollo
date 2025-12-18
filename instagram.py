from persistencia import Persistencia
from pathlib import Path

BASE_URL = Path(__file__).parent

class Instagram:
    def __init__(self, page):
        self.page = page

    def abrir_perfil(self, url):
        self.page.goto(url, timeout=50000)
        self._cerrar_popup()

    def _cerrar_popup(self):
        try:
            self.page.click('svg[aria-label="Cerrar"]', timeout=3000)
        except:
            pass

    def obtener_followers(self, max_scrolls=20, max_no_change=5, max_followers=None):
        self.page.wait_for_selector("a[href$='/following/']", timeout=40000)
        self.page.click("a[href$='/followers/']")
        self.page.wait_for_timeout(3000)

        dialog = self.page.wait_for_selector("div[role='dialog']", timeout=30000)

        usernames = set()
        scroll_count = 0
        no_change = 0
        last_count = 0

        box = dialog.bounding_box()
        x = box["x"] + box["width"] / 2
        y = box["y"] + box["height"] / 2

        while scroll_count < max_scrolls and no_change < max_no_change:
            scroll_count += 1

            nuevos = self.page.evaluate("""
                Array.from(
                    document.querySelectorAll('div[role="dialog"] a[role="link"]')
                )
                .map(a => a.getAttribute('href'))
                .filter(h => h && /^\\/[a-zA-Z0-9._]+\\/$/.test(h))
                .map(h => h.slice(1, -1))
            """)

            usernames.update(nuevos)

            # Corte por límite
            if max_followers is not None and len(usernames) >= max_followers:
                print(f"[INFO] Límite alcanzado: {max_followers}")
                usernames = set(list(usernames)[:max_followers])
                break

            self.page.mouse.move(x, y)
            self.page.mouse.wheel(0, 1200)
            self.page.wait_for_timeout(3000)

            if len(usernames) == last_count:
                no_change += 1
            else:
                no_change = 0
                last_count = len(usernames)

            print(f"[DEBUG] scroll={scroll_count}, usuarios={len(usernames)}")

        # ✅ Guardado FINAL (una sola vez)
        Persistencia.guardar_json(
            BASE_URL / "followers.json",
            sorted(usernames)
        )

        return list(usernames)


    def get_user_info(self, username):
        url = f"https://www.instagram.com/{username}/"
        self.page.goto(url, wait_until="domcontentloaded", timeout=10000)

        is_private = self.page.locator("text=privada").count() > 0

        followers = None
        following = None

        try:
            stats = self.page.locator("header section ul li")
            count = stats.count()  # 🔥 UNA sola vez
            for i in range(count):
                text = stats.nth(i).inner_text().lower()
                if "seguidores" in text:
                    followers = parse_instagram_number(text.split()[0])
                elif "seguidos" in text or "following" in text:
                    following = parse_instagram_number(text.split()[0])
        except:
            pass

        # Nombre / descripción
        try:
            description = self.page.locator("header h2, header span[dir='auto']").first.inner_text()
        except:
            description = None

        # Bio
        try:
            bio = self.page.locator("header section span[dir='auto']").nth(1).inner_text()
        except:
            bio = None

        return {
            "username": username,
            "private": is_private,
            "followers": followers,
            "following": following,
            "description": description,
            "bio": bio
        }


def parse_instagram_number(text):
    """
    Convierte strings de Instagram a número entero:
    '118' -> 118
    '15k' -> 15000
    '1.2M' -> 1200000
    """
    text = text.lower().replace(",", "").strip()
    if "k" in text:
        return int(float(text.replace("k","")) * 1_000)
    elif "m" in text:
        return int(float(text.replace("m","")) * 1_000_000)
    else:
        return int(text)
