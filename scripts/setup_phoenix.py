import os
import re
import subprocess
from PIL import Image, ImageDraw

RES_DIR = "TMessagesProj/src/main/res"
LOGO_PATH = os.path.join(RES_DIR, "phoenix_logo.png")
APP_NAME = "Phoenix"
NEW_PACKAGE = "uz.phoenix.messenger"


def make_round_icon(img):
    size = img.size
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0) + size, fill=255)
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    out.paste(img, (0, 0), mask=mask)
    return out


def update_icons():
    if not os.path.exists(LOGO_PATH):
        print(f"XATO: {LOGO_PATH} topilmadi!")
        return

    base_img = Image.open(LOGO_PATH).convert("RGBA")
    sizes = {
        "mipmap-mdpi": 48,
        "mipmap-hdpi": 72,
        "mipmap-xhdpi": 96,
        "mipmap-xxhdpi": 144,
        "mipmap-xxxhdpi": 192,
    }

    for folder, px in sizes.items():
        target_dir = os.path.join(RES_DIR, folder)
        os.makedirs(target_dir, exist_ok=True)
        resized = base_img.resize((px, px), Image.Resampling.LANCZOS)
        resized.save(os.path.join(target_dir, "ic_launcher.png"), "PNG")
        round_img = make_round_icon(resized)
        round_img.save(os.path.join(target_dir, "ic_launcher_round.png"), "PNG")

    drawable_v24 = os.path.join(RES_DIR, "drawable-v24")
    os.makedirs(drawable_v24, exist_ok=True)
    fg_img = base_img.resize((432, 432), Image.Resampling.LANCZOS)
    fg_img.save(os.path.join(drawable_v24, "ic_launcher_foreground_phoenix.png"), "PNG")

    anydpi_dir = os.path.join(RES_DIR, "mipmap-anydpi-v26")
    os.makedirs(anydpi_dir, exist_ok=True)
    adaptive_xml = '''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@android:color/black"/>
    <foreground android:drawable="@drawable/ic_launcher_foreground_phoenix"/>
</adaptive-icon>
'''
    for xml_name in ["ic_launcher.xml", "ic_launcher_round.xml"]:
        with open(os.path.join(anydpi_dir, xml_name), "w", encoding="utf-8") as f:
            f.write(adaptive_xml)
    print("1. Ikonkalar yangilandi!")


def update_all_names():
    for root, _, files in os.walk(RES_DIR):
        if "strings.xml" in files:
            path = os.path.join(root, "strings.xml")
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()

            new_content = re.sub(
                r'(<string name="AppName"[^>]*>).*?(</string>)',
                rf'\g<1>{APP_NAME}\g<2>',
                content
            )
            new_content = re.sub(r'>([^<]*?)NagramX([^<]*?)<', rf'>\g<1>{APP_NAME}\g<2><', new_content)
            new_content = re.sub(r'>([^<]*?)Nagram([^<]*?)<', rf'>\g<1>{APP_NAME}\g<2><', new_content)

            if new_content != content:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(new_content)
    print(f"2. Ilova va ichki menyu matnlari '{APP_NAME}' ga o'zgartirildi!")


def update_package_and_apk_name():
    # Butun loyiha bo'ylab barcha konfiguratsiya fayllarida nu.gpu.nagram ni almashtirish
    target_exts = (".gradle", ".kts", ".properties", ".json", ".xml")
    for root, dirs, files in os.walk("."):
        if ".git" in dirs:
            dirs.remove(".git")
        for file in files:
            if file.endswith(target_exts):
                path = os.path.join(root, file)
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        content = f.read()
                    if "nu.gpu.nagram" in content:
                        content = content.replace("nu.gpu.nagram", NEW_PACKAGE)
                        with open(path, "w", encoding="utf-8") as f:
                            f.write(content)
                        print(f"   -> Paket yangilandi: {path}")
                except Exception:
                    pass

    # Chiqadigan APK fayl nomidagi Nagram/NagramX so'zini Phoenix qilish
    for g_path in ["TMessagesProj/build.gradle", "TMessagesProj/build.gradle.kts", "TMessagesProj_App/build.gradle"]:
        if os.path.exists(g_path):
            with open(g_path, "r", encoding="utf-8") as f:
                code = f.read()
            code = code.replace('"NagramX', '"Phoenix').replace('"Nagram', '"Phoenix')
            code = code.replace("'NagramX", "'Phoenix").replace("'Nagram", "'Phoenix")
            with open(g_path, "w", encoding="utf-8") as f:
                f.write(code)

    print(f"3. Paket nomi ({NEW_PACKAGE}) va APK fayl nomi Phoenix qilindi!")


def enable_global_blur():
    shared_cfg = "TMessagesProj/src/main/java/org/telegram/messenger/SharedConfig.java"
    if os.path.exists(shared_cfg):
        with open(shared_cfg, "r", encoding="utf-8") as f:
            code = f.read()
        code = re.sub(r'public static boolean chatBlur\s*=\s*false;', 'public static boolean chatBlur = true;', code)
        with open(shared_cfg, "w", encoding="utf-8") as f:
            f.write(code)
        print("4. Global Liquid Glass blur yoqildi!")


def fix_signing():
    keystore_path = os.path.abspath("phoenix_release.jks")
    if not os.path.exists(keystore_path):
        subprocess.run([
            "keytool", "-genkey", "-v",
            "-keystore", keystore_path,
            "-alias", "phoenix",
            "-keyalg", "RSA",
            "-keysize", "2048",
            "-validity", "10000",
            "-storepass", "phoenix123",
            "-keypass", "phoenix123",
            "-dname", "CN=Phoenix, OU=Dev, O=Phoenix, L=Namangan, S=Uzbekistan, C=UZ"
        ], check=True)

    for gradle_path in ["TMessagesProj/build.gradle", "TMessagesProj/build.gradle.kts"]:
        if os.path.exists(gradle_path):
            with open(gradle_path, "r", encoding="utf-8") as f:
                g_code = f.read()

            match = re.search(r'signingConfigs\s*\{', g_code)
            if match:
                start = match.start()
                brace_count = 0
                end = start
                for i in range(match.end() - 1, len(g_code)):
                    if g_code[i] == '{':
                        brace_count += 1
                    elif g_code[i] == '}':
                        brace_count -= 1
                        if brace_count == 0:
                            end = i + 1
                            break

                new_signing = f'''signingConfigs {{
        release {{
            storeFile file("{keystore_path}")
            storePassword "phoenix123"
            keyAlias "phoenix"
            keyPassword "phoenix123"
        }}
        debug {{
            storeFile file("{keystore_path}")
            storePassword "phoenix123"
            keyAlias "phoenix"
            keyPassword "phoenix123"
        }}
    }}'''
                g_code = g_code[:start] + new_signing + g_code[end:]
                with open(gradle_path, "w", encoding="utf-8") as f:
                    f.write(g_code)
                print("5. Keystore yaratildi va signingConfigs xatosiz ulandi!")


if __name__ == "__main__":
    update_icons()
    update_all_names()
    update_package_and_apk_name()
    enable_global_blur()
    fix_signing()
