#!/usr/bin/env python3
"""
GameSpin - Random Game Picker

Randomly selects games from three sources:
- PC games from GNOME Cartridges library
- ROMs from EmulationStation-DE (EmuDeck) ROM directory structure
- Console games from a custom CSV file
"""

import csv
import json
import os
import random
from pathlib import Path
from typing import List, Tuple

# ========== CONFIGURATION ==========
# Path to GNOME Cartridges PC games directory
CARTRIDGES_PATH = Path.home() / ".var/app/page.kramo.Cartridges/data/cartridges/games"

# Path to EmuDeck ROMs directory (EmulationStation-DE structure)
ROMS_PATH = Path("/path/to/roms")  # Edit this path to your ROMs directory

# Path to custom console games CSV file
CONSOLE_GAMES_CSV = Path.home() / "console_games.csv"  # Edit this path

# List of console/system names that you own physically and can play on real hardware
# (These correspond to the directory names in ROMS_PATH)
OWNED_CONSOLES = [
    "ps2",
    "nds",
    "3ds",
    "gba",
    "ps4",
]  # Edit this list for your owned consoles

# List of systems that can be emulated on your phone (e.g., Lemuroid on Android)
# or on a retro handheld device
PHONE_EMULATED_SYSTEMS = [
    "atari2600",
    "atari7800",
    "atarilynx",
    "nes",
    "snes",
    "gb",
    "gbc",
    "gba",
    "n64",
    "nds",
    "3ds",
    "genesis",
    "megadrive",
    "segacd",
    "megacd",
    "mastersystem",
    "gamegear",
    "psx",
    "psp",
    "arcade",
    "fbneo",
    "pcengine",
    "tg16",
    "ngp",
    "ngpc",
    "wonderswan",
    "wonderswancolor",
]

# Human-readable names for sources (PC games from Cartridges)
SOURCE_NAMES = {
    "heroic_gog": "GOG (Heroic)",
    "heroic_epic": "Epic Games (Heroic)",
    "heroic_amazon": "Amazon Games (Heroic)",
    "heroic_sideload": "Sideload (Heroic)",
    "steam": "Steam",
    "desktop": "Flatpak",
    "flatpak": "Flatpak",
    "itch": "itch.io",
    "lutris": "Lutris",
    "lutris_wine": "Lutris",
    "bottles": "Bottles",
}

# Human-readable names for systems (ROMs from EmuDeck)
SYSTEM_NAMES = {
    # Nintendo
    "3ds": "Nintendo 3DS",
    "n3ds": "Nintendo 3DS",
    "nds": "Nintendo DS",
    "n64": "Nintendo 64",
    "n64dd": "Nintendo 64DD",
    "nes": "NES",
    "famicom": "Famicom",
    "fds": "Famicom Disk System",
    "snes": "SNES",
    "sfc": "Super Famicom",
    "sneshd": "SNES HD",
    "snesna": "SNES (North America)",
    "satellaview": "Satellaview",
    "sufami": "Sufami Turbo",
    "gba": "Game Boy Advance",
    "gbc": "Game Boy Color",
    "gb": "Game Boy",
    "sgb": "Super Game Boy",
    "gc": "GameCube",
    "gamecube": "GameCube",
    "wii": "Wii",
    "wiiu": "Wii U",
    "switch": "Nintendo Switch",
    "switch-dlc-updates": "Nintendo Switch (DLC/Updates)",
    "virtualboy": "Virtual Boy",
    "pokemini": "Pokemon Mini",
    "gameandwatch": "Game & Watch",
    # Sega
    "genesis": "Sega Genesis",
    "megadrive": "Sega Mega Drive",
    "megadrivejp": "Sega Mega Drive (Japan)",
    "genesiswide": "Sega Genesis (Widescreen)",
    "mastersystem": "Sega Master System",
    "gamegear": "Sega Game Gear",
    "dreamcast": "Sega Dreamcast",
    "saturn": "Sega Saturn",
    "saturnjp": "Sega Saturn (Japan)",
    "sega32x": "Sega 32X",
    "sega32xjp": "Sega 32X (Japan)",
    "sega32xna": "Sega 32X (North America)",
    "segacd": "Sega CD",
    "megacd": "Sega Mega-CD",
    "megacdjp": "Sega Mega-CD (Japan)",
    "sg-1000": "SG-1000",
    "naomi": "Naomi",
    "naomi2": "Naomi 2",
    "naomigd": "Naomi GD-ROM",
    "atomiswave": "Atomiswave",
    "model2": "Sega Model 2",
    "model3": "Sega Model 3",
    # Sony PlayStation
    "ps1": "PlayStation",
    "psx": "PlayStation",
    "ps2": "PlayStation 2",
    "ps3": "PlayStation 3",
    "ps4": "PlayStation 4",
    "psp": "PlayStation Portable",
    "psvita": "PlayStation Vita",
    # Arcade
    "arcade": "Arcade",
    "mame": "MAME",
    "mame-advmame": "MAME (AdvanceMAME)",
    "mame-mame4all": "MAME4ALL",
    "fba": "FinalBurn Alpha",
    "fbneo": "FinalBurn Neo",
    "neogeo": "Neo Geo",
    "neogeocdjp": "Neo Geo CD (Japan)",
    "neogeocd": "Neo Geo CD",
    "cps": "CPS (Capcom Play System)",
    "cps1": "CPS-1",
    "cps2": "CPS-2",
    "cps3": "CPS-3",
    "daphne": "Daphne (Laserdisc)",
    # Atari
    "atari800": "Atari 800",
    "atari2600": "Atari 2600",
    "atari5200": "Atari 5200",
    "atari7800": "Atari 7800",
    "atarijaguar": "Atari Jaguar",
    "atarijaguarcd": "Atari Jaguar CD",
    "atarilynx": "Atari Lynx",
    "atarist": "Atari ST",
    "atarixe": "Atari XE",
    "astrocde": "Bally Astrocade",
    # NEC
    "pcengine": "PC Engine",
    "pcenginecd": "PC Engine CD",
    "tg16": "TurboGrafx-16",
    "tg-cd": "TurboGrafx-CD",
    "supergrafx": "SuperGrafx",
    "pcfx": "PC-FX",
    "pc88": "PC-8800",
    "pc98": "PC-9800",
    # Other Consoles
    "3do": "3DO",
    "amiga": "Amiga",
    "amiga600": "Amiga 600",
    "amiga1200": "Amiga 1200",
    "amigacd32": "Amiga CD32",
    "cdtv": "Commodore CDTV",
    "c64": "Commodore 64",
    "c16": "Commodore 16",
    "vic20": "Commodore VIC-20",
    "colecovision": "ColecoVision",
    "intellivision": "Intellivision",
    "channelf": "Fairchild Channel F",
    "odyssey2": "Magnavox Odyssey 2",
    "videopac": "Videopac",
    "vectrex": "Vectrex",
    "wonderswan": "WonderSwan",
    "wonderswancolor": "WonderSwan Color",
    "ngp": "Neo Geo Pocket",
    "ngpc": "Neo Geo Pocket Color",
    "msx": "MSX",
    "msx1": "MSX1",
    "msx2": "MSX2",
    "msxturbor": "MSX Turbo R",
    "spectravideo": "Spectravideo",
    "crvision": "CreatiVision",
    "arcadia": "Emerson Arcadia 2001",
    "gx4000": "Amstrad GX4000",
    "amstradcpc": "Amstrad CPC",
    "supervision": "Watara Supervision",
    "megaduck": "Mega Duck",
    "pv1000": "Casio PV-1000",
    "gamegear": "Sega Game Gear",
    "gamecom": "Game.com",
    "vsmile": "VTech V.Smile",
    "palm": "Palm OS",
    "pico8": "PICO-8",
    "tic80": "TIC-80",
    "lcdgames": "LCD Handheld Games",
    # Computers
    "dos": "DOS",
    "pc": "PC",
    "desktop": "Desktop",
    "macintosh": "Macintosh",
    "apple2": "Apple II",
    "apple2gs": "Apple IIGS",
    "zxspectrum": "ZX Spectrum",
    "zx81": "ZX81",
    "bbcmicro": "BBC Micro",
    "oric": "Oric",
    "dragon32": "Dragon 32",
    "coco": "TRS-80 Color Computer",
    "trs-80": "TRS-80",
    "ti99": "TI-99/4A",
    "to8": "Thomson TO8",
    "tanodragon": "Tano Dragon",
    "x1": "Sharp X1",
    "x68000": "Sharp X68000",
    "fmtowns": "FM Towns",
    "samcoupe": "SAM Coupé",
    # Engines/Platforms
    "scummvm": "ScummVM",
    "doom": "Doom",
    "quake": "Quake",
    "openbor": "OpenBOR",
    "solarus": "Solarus",
    "easyrpg": "EasyRPG",
    "stratagus": "Stratagus",
    "mugen": "M.U.G.E.N",
    "cavestory": "Cave Story",
    "flash": "Flash",
    "j2me": "Java ME",
    "pico8": "PICO-8",
    "tic80": "TIC-80",
    "chailove": "ChaiLove",
    "lutro": "Lutro",
    "wasm4": "WASM-4",
    "uzebox": "Uzebox",
    "arduboy": "Arduboy",
    "zmachine": "Z-Machine",
    # Modern/Streaming
    "android": "Android",
    "epic": "Epic Games",
    "steam": "Steam",
    "lutris": "Lutris",
    "kodi": "Kodi",
    "cloud": "Cloud Gaming",
    "moonlight": "Moonlight",
    "remoteplay": "Remote Play",
    "primehacks": "PrimeHack",
    "ports": "Ports",
    "generic-applications": "Generic Applications",
    "emulators": "Emulators",
    # Other
    "mess": "MESS",
    "multivision": "MultiVision",
    "moto": "MOTO",
    "cdimono1": "Philips CD-i",
    "symbian": "Symbian",
    "xbox": "Xbox",
    "xbox360": "Xbox 360",
}
# ===================================


class GameSpin:
    def __init__(self, console_games_csv: Path = None):
        self.cartridges_path = CARTRIDGES_PATH
        self.roms_path = ROMS_PATH
        self.console_games_csv = console_games_csv or CONSOLE_GAMES_CSV

    def format_title(self, title: str) -> str:
        """Format game title with proper capitalization and article placement"""
        # Move trailing articles to the front
        trailing_articles = [", the", ", a", ", an"]
        for article in trailing_articles:
            if title.lower().endswith(article):
                # Remove the trailing article and add it to the front
                article_word = article[2:].capitalize()  # Remove ", " and capitalize
                title = article_word + " " + title[: -len(article)]
                break

        # Apply title case
        title = title.title()

        # Fix common gaming acronyms and abbreviations that should be uppercase
        replacements = {
            "Rpg": "RPG",
            "Fps": "FPS",
            "Rts": "RTS",
            "Mmo": "MMO",
            "Dlc": "DLC",
            "Hd": "HD",
            "Ii": "II",
            "Iii": "III",
            "Iv": "IV",
            "Vi": "VI",
            "Vii": "VII",
            "Viii": "VIII",
            "Ix": "IX",
            "Vs": "VS",
            "Usa": "USA",
            "Uk": "UK",
            "Dx": "DX",
            "Ex": "EX",
            "Gba": "GBA",
            "Nds": "NDS",
            "3d": "3D",
            "2d": "2D",
        }

        for old, new in replacements.items():
            # Use word boundaries to avoid partial replacements
            title = title.replace(f" {old} ", f" {new} ")
            title = title.replace(f" {old}", f" {new}")
            if title.startswith(f"{old} "):
                title = f"{new} " + title[len(old) + 1 :]
            if title.endswith(f" {old}"):
                title = title[: -len(old)] + new

        return title

    def get_pc_games(self) -> List[Tuple[str, str]]:
        """Get all PC games from GNOME Cartridges library"""
        games = []

        if not self.cartridges_path.exists():
            print(f"Warning: Cartridges directory not found at {self.cartridges_path}")
            return games

        for json_file in self.cartridges_path.glob("*.json"):
            try:
                with open(json_file, "r") as f:
                    data = json.load(f)
                    # Skip if the game is hidden, removed, or blacklisted
                    if (
                        data.get("hidden", False)
                        or data.get("removed", False)
                        or data.get("blacklisted", False)
                    ):
                        continue

                    name = data.get("name", "Unknown")
                    source = data.get("source", "unknown")
                    # Convert source to human-readable name
                    readable_source = SOURCE_NAMES.get(source.lower(), source)
                    games.append((name, readable_source))
            except (json.JSONDecodeError, KeyError, IOError) as e:
                print(f"Warning: Could not read {json_file}: {e}")
                continue

        return games

    def get_roms(self) -> List[Tuple[str, str]]:
        """Get all ROMs from EmuDeck directory (EmulationStation-DE structure)"""
        roms = []

        if not self.roms_path.exists():
            print(f"Warning: ROMs directory not found at {self.roms_path}")
            return roms

        # Skip metadata files and other non-ROM files
        skip_files = {
            "systeminfo.txt",
            "metadata.txt",
            "gamelist.xml",
            ".DS_Store",
            "portable.txt",
            "recent.toml",
        }
        skip_extensions = {
            ".txt",
            ".html",
            ".htm",
            ".md",
            ".markdown",
            ".toml",
            ".sh",
            ".exe",
            ".dll",
            ".bat",
            ".bak",
            ".log",
            ".ini",
            ".cfg",
            ".conf",
            ".json",
            ".xml",
        }

        for system_dir in self.roms_path.iterdir():
            if not system_dir.is_dir():
                continue

            system_name = system_dir.name

            # Special case: Xbox 360 stores ROMs in a 'roms' subdirectory
            search_dirs = [system_dir]
            if system_name.lower() == "xbox360":
                roms_subdir = system_dir / "roms"
                if roms_subdir.exists() and roms_subdir.is_dir():
                    search_dirs = [roms_subdir]

            for search_dir in search_dirs:
                for rom_file in search_dir.iterdir():
                    # Skip if it's a directory, hidden file, metadata file, or unwanted extension
                    if (
                        rom_file.is_dir()
                        or rom_file.name.startswith(".")
                        or rom_file.name in skip_files
                        or rom_file.suffix.lower() in skip_extensions
                    ):
                        continue

                    # Clean up the ROM name (remove extension and common tags)
                    name = rom_file.stem
                    # Remove common ROM tags like (U), [!], etc.
                    import re

                    name = re.sub(r"\s*[\(\[].*?[\)\]]", "", name)
                    name = name.replace("_", " ").strip()

                    # Convert system name to human-readable name
                    readable_system = SYSTEM_NAMES.get(system_name.lower(), system_name)
                    # Format the title for better readability
                    formatted_name = self.format_title(name)
                    roms.append((formatted_name, readable_system))

        return roms

    def get_console_games(self) -> List[Tuple[str, str]]:
        """Get console games from custom CSV file"""
        games = []

        if not self.console_games_csv.exists():
            print(f"Warning: Console games CSV not found at {self.console_games_csv}")
            return games

        try:
            with open(self.console_games_csv, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    title = row.get("title", "Unknown").strip()
                    system = row.get("system", "Unknown").strip()
                    source = row.get("source", "").strip()

                    # Format: "Game Title (System - Source)"
                    display_source = f"{system}"
                    if source:
                        display_source += f" - {source}"

                    games.append((title, display_source))
        except (IOError, csv.Error) as e:
            print(f"Warning: Could not read {self.console_games_csv}: {e}")

        return games

    def pick_games(self, num_picks: int = 3) -> None:
        """Pick random games and display them"""
        pc_games = self.get_pc_games()
        roms = self.get_roms()
        console_games = self.get_console_games()

        # Clear screen
        print("\033[2J\033[H", end="")

        print("\033[1;36m")  # Bright cyan
        print("   ▄████  ▄▄▄       ███▄ ▄███▓▓█████   ██████  ██▓███   ██▓ ███▄    █ ")
        print("  ██▒ ▀█▒▒████▄    ▓██▒▀█▀ ██▒▓█   ▀ ▒██    ▒ ▓██░  ██▒▓██▒ ██ ▀█   █ ")
        print(" ▒██░▄▄▄░▒██  ▀█▄  ▓██    ▓██░▒███   ░ ▓██▄   ▓██░ ██▓▒▒██▒▓██  ▀█ ██▒")
        print(" ░▓█  ██▓░██▄▄▄▄██ ▒██    ▒██ ▒▓█  ▄   ▒   ██▒▒██▄█▓▒ ▒░██░▓██▒  ▐▌██▒")
        print(" ░▒▓███▀▒ ▓█   ▓██▒▒██▒   ░██▒░▒████▒▒██████▒▒▒██▒ ░  ░░██░▒██░   ▓██░")
        print("  ░▒   ▒  ▒▒   ▓▒█░░ ▒░   ░  ░░░ ▒░ ░▒ ▒▓▒ ▒ ░▒▓▒░ ░  ░░▓  ░ ▒░   ▒ ▒ ")
        print("   ░   ░   ▒   ▒▒ ░░  ░      ░ ░ ░  ░░ ░▒  ░ ░░▒ ░      ▒ ░░ ░░   ░ ▒░")
        print(" ░ ░   ░   ░   ▒   ░      ░      ░   ░  ░  ░  ░░        ▒ ░   ░   ░ ░ ")
        print("       ░       ░  ░       ░      ░  ░      ░            ░           ░ ")
        print("\033[0m")  # Reset colors

        # Pick PC games
        if pc_games:
            num_pc = min(num_picks, len(pc_games))
            selected_pc = random.sample(pc_games, num_pc)

            print("\033[1;35m" + f"🖥️  PC GAMES ({len(pc_games)} total):" + "\033[0m")
            print("─" * 72)
            for i, (name, source) in enumerate(selected_pc, 1):
                print(f"  \033[1;37m{i}.\033[0m {name}")
                print(f"     \033[1;35m└─\033[0m Source: {source}")
            print()
        else:
            print("⚠️  No PC games found in Cartridges")
            print()

        # Pick ROMs
        if roms:
            num_roms = min(num_picks, len(roms))
            selected_roms = random.sample(roms, num_roms)

            print("\033[1;32m" + f"🕹️  ROMS ({len(roms)} total):" + "\033[0m")
            print("─" * 72)
            for i, (name, system) in enumerate(selected_roms, 1):
                # Check if this system can be played on real hardware or phone
                # We need to check against the original system directory names, not the readable names
                # So we reverse-lookup the system name from SYSTEM_NAMES
                original_system = None
                for key, value in SYSTEM_NAMES.items():
                    if value == system:
                        original_system = key
                        break

                icons = []
                highlight = False
                if original_system:
                    on_console = original_system.lower() in [
                        c.lower() for c in OWNED_CONSOLES
                    ]
                    on_phone = original_system.lower() in [
                        s.lower() for s in PHONE_EMULATED_SYSTEMS
                    ]

                    if on_console and on_phone:
                        icons = "🎮📱"
                        highlight = True
                    elif on_console:
                        icons = "🎮"
                        highlight = True
                    elif on_phone:
                        icons = "📱"
                        highlight = True

                # Highlight game title if playable on console/phone (bright white like numbers)
                if highlight:
                    print(f"  \033[1;37m{i}.\033[0m \033[1;37m{name}\033[0m")
                else:
                    print(f"  \033[1;37m{i}.\033[0m {name}")

                if icons:
                    print(f"     \033[1;32m└─\033[0m System: {system} {icons}")
                else:
                    print(f"     \033[1;32m└─\033[0m System: {system}")
            print()
        else:
            print("⚠️  No ROMs found")
            print()

        # Pick Console games
        if console_games:
            num_console = min(num_picks, len(console_games))
            selected_console = random.sample(console_games, num_console)

            print(
                "\033[1;33m"
                + f"📀 CONSOLE GAMES ({len(console_games)} total):"
                + "\033[0m"
            )
            print("─" * 72)
            for i, (name, source) in enumerate(selected_console, 1):
                print(f"  \033[1;37m{i}.\033[0m {name}")
                print(f"     \033[1;33m└─\033[0m {source}")
            print()
        else:
            print("⚠️  No console games found")
            print()


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="""Pick random games from three sources:
  - PC games from GNOME Cartridges library
  - ROMs from EmuDeck (EmulationStation-DE structure)
  - Console games from custom CSV file""",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
Configuration:
  Edit the paths at the top of this script to configure game sources:
  - CARTRIDGES_PATH (GNOME Cartridges): {CARTRIDGES_PATH}
  - ROMS_PATH (EmuDeck ROMs): {ROMS_PATH}
  - CONSOLE_GAMES_CSV (Custom CSV): {CONSOLE_GAMES_CSV}

Examples:
  %(prog)s                           Pick 3 games from each category (default)
  %(prog)s -n 5                      Pick 5 games from each category
  %(prog)s --number 1                Pick 1 game from each category
  %(prog)s --csv ~/my_games.csv      Use a custom CSV file for console games
        """,
    )
    parser.add_argument(
        "-n",
        "--number",
        type=int,
        default=3,
        metavar="N",
        help="Number of games to pick from each category (default: 3)",
    )
    parser.add_argument(
        "--csv",
        type=Path,
        metavar="FILE",
        help=f"Path to CSV file containing console games (default: {CONSOLE_GAMES_CSV})",
    )

    args = parser.parse_args()

    if args.number < 1:
        parser.error("Number of games must be at least 1")

    spinner = GameSpin(console_games_csv=args.csv)
    spinner.pick_games(args.number)


if __name__ == "__main__":
    main()
