import os
import re
from PIL import Image, ImageDraw

RES_DIR = "TMessagesProj/src/main/res"
LOGO_PATH = os.path.join(RES_DIR, "phoenix_logo.png")
APP_NAME = "Phoenix"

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

    # Adaptive icon (Android 8+) uchun foreground rasm va XML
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
    print("Ikonkalar muvaffaqiyatli yangilandi!")

def update_app_name():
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
            if new_content != content:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(new_content)
    print(f"Ilova nomi '{APP_NAME}' ga o'zgartirildi!")

def enable_global_blur():
    shared_cfg = "TMessagesProj/src/main/java/org/telegram/messenger/SharedConfig.java"
    if os.path.exists(shared_cfg):
        with open(shared_cfg, "r", encoding="utf-8") as f:
            code = f.read()
        code = re.sub(r'public static boolean chatBlur\s*=\s*false;', 'public static boolean chatBlur = true;', code)
        with open(shared_cfg, "w", encoding="utf-8") as f:
            f.write(code)
        print("Global Liquid Glass blur yoqildi!")
import subprocess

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

    # TMessagesProj/build.gradle ichidagi signingConfigs ni yangilash
    gradle_path = "TMessagesProj/build.gradle"
    if os.path.exists(gradle_path):
        with open(gradle_path, "r", encoding="utf-8") as f:
            g_code = f.read()

        # release signingConfig blokini tayyor kalitga yo'naltirish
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
        g_code = re.sub(r'signingConfigs\s*\{[\s\S]*?\n\s*\}', new_signing, g_code, count=1)
        with open(gradle_path, "w", encoding="utf-8") as f:
            f.write(g_code)
        print("Keystore yaratildi va signingConfigs ulandi!")

if __name__ == "__main__":
    update_icons()
    update_app_name()
    enable_global_blur()
    fix_signing()

