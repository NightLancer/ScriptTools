# Author: NightLancerX; License: GPL-3.0 [https://github.com/NightLancer/ScriptTools/blob/main/LICENSE]
import os
import re
import shutil
import argparse
try:
    from colorama import init, Fore
except ImportError:
    Fore_GREEN, Fore_RED, Fore_YELLOW = '','',''
else: 
    init(autoreset=True)
    Fore_GREEN = Fore.GREEN
    Fore_RED = Fore.RED
    Fore_YELLOW = Fore.YELLOW

def collect_ini(path, ignore=True):
    ini_files = []
    for root, _, files in os.walk(path):
        for file in files:
            if (ignore and "DISABLED" in file.upper()):
                continue
            if os.path.splitext(file)[1] == ".ini":
                ini_files.append(os.path.join(root, file))
    return ini_files

def make_backup(ini_path):
    folder, filename = os.path.split(ini_path)
    backup_name = filename.replace(".ini", "_ini.backup")
    backup_path = os.path.join(folder, backup_name)

    # Always overwrite existing backup
    shutil.copy2(ini_path, backup_path)
    print(f"Backup created: {Fore_YELLOW}{backup_name}")
    return backup_path

def restore_backups(path):
    restored = 0
    for root, _, files in os.walk(path):
        for file in files:
            if file.endswith("_ini.backup"):
                backup_path = os.path.join(root, file)
                ini_path = os.path.join(root, file.replace("_ini.backup", ".ini"))

                if os.path.exists(ini_path):
                    os.remove(ini_path)

                os.rename(backup_path, ini_path)
                print(f"Restored backup -> {Fore_GREEN}{ini_path}")
                restored += 1

    if not restored:
        print("No backup files found to restore.")

def process(ini_path):
    with open(ini_path, 'r', encoding="utf-8") as file:
        content = file.read()

    pattern = r"(condition\s*=\s*.*?)(?=\r?\n)"

    count = 0
    locked = 0
    def replace_match(match):
        nonlocal count, locked
        text = match.group(1)
        if "SwapLock" in text:
            locked += 1
            return text
        count += 1
        return text + " && $\SwapLock\\locked == 0"

    updated_content = re.sub(pattern, replace_match, content)
    print(f"Conditions processed: {Fore_GREEN}{count}")
    if locked:
        print(f"Already locked conditions: {Fore_YELLOW}{locked}")

    if updated_content != content:
        make_backup(ini_path)
        with open(ini_path, 'w', encoding="utf-8") as file:
            file.write(updated_content)
        print(f"{os.path.basename(ini_path)} has been updated.\n")
    else:
        print("No replacements made.\n")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('-p', "--path", type=str, help="path to mod folder")
    parser.add_argument("-r", "--restore", action="store_true", help="Restore from DISABLED_*_backup.ini files")
    args = parser.parse_args()

    cwd = args.path if args.path else os.getcwd()

    if args.restore:
        restore_backups(cwd)
        return

    ini_files = collect_ini(cwd)
    for ini_file in ini_files:
        print(f"\nProcessing - {os.path.basename(ini_file)}")
        process(ini_file)

if __name__ == "__main__":
    main()

# os.system("pause")