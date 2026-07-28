#!/usr/bin/env python3
"""QR Kod Oluşturucu / Okuyucu (CLI) — metin, WiFi, vCard. qrcode (+ okuma için pyzbar).
    python qr.py text "Merhaba" -o m.png
    python qr.py wifi --ssid EvAg --password 12345 -o wifi.png
    python qr.py vcard --name "Ali Veli" --phone 5551234567 --email a@b.com -o kart.png
    python qr.py read m.png                 # (pyzbar gerekli)
    python qr.py text "Merhaba" --ascii     # terminalde ASCII QR
"""
import sys as _sys
try:
    _sys.stdout.reconfigure(encoding="utf-8")
    _sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass
import argparse, sys

try:
    import qrcode
except ImportError:
    sys.exit("⚠️ qrcode gerekli:  pip install qrcode[pil]")


def save(data, out, ascii_mode):
    qr = qrcode.QRCode(box_size=10, border=2)
    qr.add_data(data); qr.make(fit=True)
    if ascii_mode:
        qr.print_ascii(invert=True)
        return
    qr.make_image(fill_color="black", back_color="white").save(out)
    print(f"✅ QR kaydedildi -> {out}\n   İçerik: {data[:60]}{'...' if len(data) > 60 else ''}")


def cmd_text(a):
    save(a.data, a.output, a.ascii)


def cmd_wifi(a):
    data = f"WIFI:T:{a.security};S:{a.ssid};P:{a.password};;"
    save(data, a.output, a.ascii)


def cmd_vcard(a):
    data = ("BEGIN:VCARD\nVERSION:3.0\n"
            f"N:{a.name}\nTEL:{a.phone}\nEMAIL:{a.email}\nEND:VCARD")
    save(data, a.output, a.ascii)


def cmd_read(a):
    try:
        from pyzbar.pyzbar import decode
        from PIL import Image
    except ImportError:
        sys.exit("⚠️ Okuma için:  pip install pyzbar pillow  (Windows'ta zbar DLL gerekebilir)")
    results = decode(Image.open(a.file))
    if not results:
        print("QR bulunamadı.")
    for r in results:
        print("📖 " + r.data.decode("utf-8", "ignore"))


def main():
    p = argparse.ArgumentParser(description="QR Kod Aracı")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("text"); s.add_argument("data"); s.add_argument("-o", "--output", default="qr.png")
    s.add_argument("--ascii", action="store_true"); s.set_defaults(fn=cmd_text)
    s = sub.add_parser("wifi"); s.add_argument("--ssid", required=True); s.add_argument("--password", default="")
    s.add_argument("--security", default="WPA"); s.add_argument("-o", "--output", default="wifi.png")
    s.add_argument("--ascii", action="store_true"); s.set_defaults(fn=cmd_wifi)
    s = sub.add_parser("vcard"); s.add_argument("--name", required=True); s.add_argument("--phone", default="")
    s.add_argument("--email", default=""); s.add_argument("-o", "--output", default="vcard.png")
    s.add_argument("--ascii", action="store_true"); s.set_defaults(fn=cmd_vcard)
    s = sub.add_parser("read"); s.add_argument("file"); s.set_defaults(fn=cmd_read)
    a = p.parse_args(); a.fn(a)


if __name__ == "__main__":
    main()
