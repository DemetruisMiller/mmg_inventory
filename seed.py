"""Starting inventory. Run `python seed.py` to wipe the database and reload it."""
from models import Equipment, db

# (name, quantity, description)
GEAR = {
    "Camera": [
        ("Canon EOS Rebel T5i DSLR Body", 5, "APS-C DSLR body with battery and charger."),
        ("Panasonic Lumix GH5 Body", 5, "Micro Four Thirds mirrorless body with V-Log L."),
        ("Panasonic HC-X2 4K Camcorder Field Kit", 3, "4K camcorder with zoom lens, dual XLR inputs and hard case."),
    ],
    "Support": [
        ("JOILCAN 74in Video Tripod", 5, "Aluminum fluid head tripod with quick-release plate."),
        ("DJI Ronin-SC Gimbal", 3, "3-axis handheld stabilizer for mirrorless cameras."),
        ("Desview T12S Teleprompter Kit", 2, "Field teleprompter with tablet clamp and remote."),
    ],
    "Audio": [
        ("Sennheiser EW 112P G4 Wireless Lav System", 10, "Transmitter, receiver and ME 2 clip-on mic."),
        ("Rode SmartLav+ Lavalier", 6, "Wired lapel mic for phones and recorders."),
        ("Sennheiser e835 Handheld Mic", 5, "Dynamic interview mic with XLR cable."),
        ("Sennheiser MKE 600 Shotgun Kit", 4, "Shotgun mic with shock mount and wind muff."),
        ("Sony MDR-7506 Headphones", 5, "Closed-back monitoring headphones."),
        ("Comica CVM-WM100 IFB Earpiece System", 6, "Director-to-talent earpiece system."),
        ("Rodecaster Pro II Podcast Kit", 1, "Production console with cables and travel case."),
    ],
    "Lighting": [
        ("GVM 800D-RGB LED Light Panel", 10, "RGB panel with barn doors, power supply and stand."),
    ],
    "Storage": [
        ("SanDisk Extreme PRO 128GB SD Card", 50, "V30 SDXC memory card."),
        ("Samsung T7 Shield 2TB SSD", 5, "Rugged portable drive for backup and editing."),
    ],
}

# Lenses are all single copies: (name, type)
CANON_LENSES = [
    ("Canon EF-S 18-55mm f/3.5-5.6 IS STM", "Standard zoom"),
    ("Canon EF-S 18-135mm f/3.5-5.6 IS USM", "All-in-one zoom"),
    ("Canon EF-S 55-250mm f/4-5.6 IS STM", "Telephoto zoom"),
    ("Canon EF-S 10-18mm f/4.5-5.6 IS STM", "Ultra-wide zoom"),
    ("Canon EF-S 24mm f/2.8 STM", "Pancake prime"),
    ("Canon EF-S 35mm f/2.8 Macro IS STM", "Macro prime"),
    ("Canon EF-S 17-55mm f/2.8 IS USM", "Fast standard zoom"),
    ("Canon EF 50mm f/1.8 STM", "Standard prime"),
    ("Canon EF 50mm f/1.4 USM", "Standard prime"),
    ("Canon EF 85mm f/1.8 USM", "Portrait prime"),
    ("Canon EF 35mm f/2 IS USM", "Wide prime"),
    ("Canon EF 28mm f/1.8 USM", "Wide prime"),
    ("Canon EF 40mm f/2.8 STM", "Pancake prime"),
    ("Canon EF 100mm f/2.8L Macro IS USM", "Macro prime"),
    ("Canon EF 24-70mm f/2.8L II USM", "Pro standard zoom"),
    ("Canon EF 24-105mm f/4L IS II USM", "Pro standard zoom"),
    ("Canon EF 70-200mm f/2.8L IS III USM", "Pro telephoto zoom"),
    ("Canon EF 16-35mm f/4L IS USM", "Pro wide zoom"),
    ("Sigma 18-35mm f/1.8 Art (EF)", "Fast zoom"),
    ("Sigma 30mm f/1.4 Art (EF)", "Fast prime"),
]

MFT_LENSES = [
    ("Panasonic 12-60mm f/3.5-5.6", "Standard zoom"),
    ("Panasonic Leica 12-60mm f/2.8-4", "Standard zoom"),
    ("Panasonic 12-35mm f/2.8 II", "Pro standard zoom"),
    ("Panasonic 35-100mm f/2.8 II", "Pro telephoto zoom"),
    ("Panasonic 45-150mm f/4-5.6", "Telephoto zoom"),
    ("Panasonic 100-300mm f/4-5.6 II", "Super-telephoto zoom"),
    ("Panasonic 7-14mm f/4", "Ultra-wide zoom"),
    ("Panasonic Leica 8-18mm f/2.8-4", "Wide zoom"),
    ("Panasonic Leica 10-25mm f/1.7", "Fast wide zoom"),
    ("Panasonic 25mm f/1.7", "Standard prime"),
    ("Panasonic Leica 25mm f/1.4 II", "Standard prime"),
    ("Panasonic 20mm f/1.7 II", "Pancake prime"),
    ("Panasonic 14mm f/2.5 II", "Pancake prime"),
    ("Panasonic Leica 15mm f/1.7", "Wide prime"),
    ("Panasonic 42.5mm f/1.7", "Portrait prime"),
    ("Panasonic Leica 42.5mm f/1.2", "Portrait prime"),
    ("Panasonic 30mm f/2.8 Macro", "Macro prime"),
    ("Olympus 12-40mm f/2.8 PRO", "Pro standard zoom"),
    ("Sigma 16mm f/1.4 DC DN (MFT)", "Wide prime"),
    ("Sigma 30mm f/1.4 DC DN (MFT)", "Standard prime"),
]


def load_gear():
    for category, rows in GEAR.items():
        for name, qty, description in rows:
            db.session.add(Equipment(name=name, category=category,
                                     total_qty=qty, description=description))
    for category, lenses in (("Lens - Canon EF", CANON_LENSES),
                             ("Lens - Micro Four Thirds", MFT_LENSES)):
        for name, kind in lenses:
            db.session.add(Equipment(name=name, category=category, total_qty=1,
                                     description=f"{kind} lens."))
    db.session.commit()


if __name__ == "__main__":
    from app import app

    with app.app_context():
        db.drop_all()
        db.create_all()
        load_gear()
    print("Database reset and inventory loaded.")