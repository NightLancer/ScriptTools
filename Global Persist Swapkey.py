# Author: NightLancerX; License: GPL-3.0 [https://github.com/NightLancer/ScriptTools/blob/main/LICENSE]
import os
import re
import sys
import argparse
import subprocess
from pathlib import Path
import winreg as reg
import time
try:
    from colorama import init, Fore
except ImportError:
    Fore_GREEN, Fore_RED, Fore_YELLOW = '','',''
else: 
    init(autoreset=True)
    Fore_GREEN = Fore.GREEN
    Fore_RED = Fore.RED
    Fore_YELLOW = Fore.YELLOW

parser = argparse.ArgumentParser()
parser.add_argument('-p', "--path", type=str, help="path to mod folder")
parser.add_argument('-a', "--reg_add", action="store_true", help="register command")
parser.add_argument('-d', "--reg_delete", action="store_true", help="unregister command")
parser.add_argument('-l', "--lock", action="store_true")
args = parser.parse_args()

master_ini_content = None

def read_master_ini(master_ini_path):
    global master_ini_content
    swapkey_mapping = {}
    try:
        with open(master_ini_path, 'r', encoding='utf-8') as file:
            master_ini_content = file.read() #save in case of namespaces later
            for line in master_ini_content.splitlines():
                match = re.match(r'\$\\mods\\([^\\]+)\\(.+?)\s*=\s*([\d\.e\-]+)', line)
                if match:
                    mod_name, swapkey, value = match.groups() #mod_name/swapkey difference seems unused
                    key = str(os.path.join(mod_name, swapkey)).lower()
                    swapkey_mapping[key] = value
                    continue
    except FileNotFoundError:
        print(f"!!!d3dx_user.ini file not found at: {master_ini_path}!!!\n")
    
    return swapkey_mapping

def collect_ini(path, ignore=True):
    ini_files = []
    for root, _, files in os.walk(path):
        for file in files:
            if (ignore and "DISABLED" in file.upper()):
                continue
            if os.path.splitext(file)[1] == ".ini":
                ini_files.append(os.path.join(root, file))
    return ini_files

def update_ini_file(modpath, file_path, swapkey_mapping):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    print(f"\nProcessing - {os.path.basename(file_path)}")
    modified = [False]  # Use a list to track modification status
    
    # Check if the file has a namespace definition
    namespace_match = re.search(r'^\s*namespace\s*=\s*(.+)$', content, re.MULTILINE | re.IGNORECASE)
    namespace = namespace_match.group(1).strip() if namespace_match else None
    
    def replace(match):
        swapkey = match.group(1)
        old_value = match.group(2)
        
        key = None
        new_value = None
        
        if namespace:
            _namespace = re.sub(r"[\\/]", ".", namespace).lower() #Eleganto ['ai' can never]
            search = re.search(rf"{_namespace}.{swapkey}\s*=\s*([\d\.e\-]+)", master_ini_content, re.IGNORECASE)
            if search:
                new_value = search.group(1)
                key = f"{namespace}\\{swapkey}"
        else:
            key = (str(Path(file_path).relative_to(modpath))+'\\'+swapkey).lower()
            new_value = swapkey_mapping.get(key)
        
        if new_value and new_value != old_value:
            print(f"{key.replace('skinselectimpact', '')}, {old_value} -> {Fore_GREEN}{new_value}")
            modified[0] = True
            return f'global persist ${swapkey} = {new_value}'
        return match.group(0)  # Return unchanged if no replacement found
    
    updated_content = re.sub(r'global persist \$(\w+)\s*=\s*([\d\.e\-]+)', replace, content)
    
    if modified[0]:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(updated_content)
    else:
        print("*No changes*")
        
def find_mod_paths(current_path):
    mods_index = current_path.rfind("Mods")
    
    if mods_index == -1:
        print("Warning: Not running from within a Mods folder!")
        return None, None
    
    modpath = current_path[:mods_index] + "Mods"
    master_ini_path = os.path.join(modpath.rsplit("Mods", 1)[0], "d3dx_user.ini")
    
    master_ini_paths = [
        master_ini_path,
        r"D:\Mods\XXMI-Launcher-Portable\SRMI\d3dx_user.ini",
        r"D:\Mods\XXMI-Launcher-Portable\ZZMI\d3dx_user.ini",
    ]
    now = time.time()

    for path in master_ini_paths:
        if os.path.exists(path):
            if now - os.path.getmtime(path) < 600:  # 10 minutes
                master_ini_path = path
                break
    else: print(Fore_YELLOW + "None of specified d3dx_user.ini files were recently updated!\nIf you are using symlinks - make sure alternative paths are correct:\n- " + "\n- ".join(master_ini_paths[1:]))
    return modpath, master_ini_path
    
def make_reg_command(target_path: Path, extra_args: str = "") -> str:
    base = f'"{target_path}"' if getattr(sys, "frozen", False) else f'py "{target_path}"'
    return f"{base} {extra_args}" if extra_args else base

def reg_add():
    script_path = Path(sys.argv[0]).resolve() #universal py/exe
    icon_path_save = (script_path.parent / 'S.ico')
    icon_path_lock = (script_path.parent / 'L.ico')
    try:
        #SaveSwapkeys
        key_path_save = r'Software\Classes\Directory\Background\shell\SaveSwapkeys'
        with reg.CreateKey(reg.HKEY_CURRENT_USER, key_path_save) as key:
            reg.SetValueEx(key, 'Icon', 0, reg.REG_SZ, str(icon_path_save))
        #SaveSwapkeys\command
        command_save = key_path_save + r'\command'
        with reg.CreateKey(reg.HKEY_CURRENT_USER, command_save) as cmd_key_save:
            reg.SetValue(cmd_key_save, None, reg.REG_SZ, make_reg_command(script_path, '--path "%V"'))
            
        #Save&LockSwapkeys (Shift+RMB)
        key_path_lock = r'Software\Classes\Directory\Background\shell\SaveLockSwapkeys'
        with reg.CreateKey(reg.HKEY_CURRENT_USER, key_path_lock) as key_lock:
            reg.SetValue(key_lock, None, reg.REG_SZ, 'Save&&Lock Swapkeys')
            reg.SetValueEx(key_lock, 'Icon', 0, reg.REG_SZ, str(icon_path_lock))
            reg.SetValueEx(key_lock, 'Extended', 0, reg.REG_SZ, '')
        #Save&LockSwapkeys\command
        command_lock = key_path_lock + r'\command'
        with reg.CreateKey(reg.HKEY_CURRENT_USER, command_lock) as cmd_key_lock:
            reg.SetValue(cmd_key_lock, None, reg.REG_SZ, make_reg_command(script_path, '--path "%V" --lock'))    
            
        print(Fore_GREEN + "Commands registered")
        
    except PermissionError:
        print(Fore_RED + "PermissionError: run as Administrator")

def reg_delete():
    try:
        reg.DeleteKey(reg.HKEY_CURRENT_USER, r'Software\Classes\Directory\Background\shell\SaveSwapkeys\command')
        reg.DeleteKey(reg.HKEY_CURRENT_USER, r'Software\Classes\Directory\Background\shell\SaveSwapkeys')
        reg.DeleteKey(reg.HKEY_CURRENT_USER, r'Software\Classes\Directory\Background\shell\SaveLockSwapkeys\command')
        reg.DeleteKey(reg.HKEY_CURRENT_USER, r'Software\Classes\Directory\Background\shell\SaveLockSwapkeys')
        print(Fore_GREEN + "Commands unregistered")
    except PermissionError: print(Fore_RED + "PermissionError: run as Administrator")
    except FileNotFoundError: print(Fore_YELLOW + "*Commands are already deleted*")

def run_swap_lock(path: str):
    frozen = getattr(sys, "frozen", False)
    base = Path(sys.executable if frozen else sys.argv[0]).resolve().parent
    target = base / ("SwapLock.exe" if frozen else "SwapLock.py")

    if not target.exists():
        raise FileNotFoundError(f"SwapLock target not found: {target}")

    cmd = [str(target), "--path", path] if frozen else [sys.executable, str(target), "--path", path]
    subprocess.run(cmd, check=True)

def main():
    path = args.path if args.path else os.getcwd()
    modpath, master_ini_path = find_mod_paths(path)
    if not modpath or not master_ini_path:
        print(Fore_RED + "Could not determine paths. Please run this script from within the Mods folder."); return
        
    print(f"Using mod path: {modpath}")
    print(f"Using master INI: {master_ini_path}")
    
    swapkey_mapping = read_master_ini(master_ini_path)
    
    if not swapkey_mapping:
        print(Fore_RED + "No valid mappings found in the d3dx_user.ini.\n"); return

    ini_files = collect_ini(os.getcwd())
    for ini_file in ini_files:
        update_ini_file(modpath, ini_file, swapkey_mapping)
        
    if args.lock:
        run_swap_lock(path)

if __name__ == "__main__":
    if args.reg_add: reg_add()
    elif args.reg_delete: reg_delete()
    else: main()

os.system("pause")