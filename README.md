
# Global Persist Swapkey
Tool for saving all currently-applied(active) swapkeys' values to a mod's ini (ensuring they will not be reset after swapping to other mod/renaming mod's folder).
Swapkeys can be additionally locked to prevent from accidental change.<br>
Supports any 3dmigoto-based modloader as long as `d3dx_user.ini` is located on same level as main `Mods` folder.<br>

## Setup:
* Download latest ![exe](https://github.com/NightLancer/ScriptTools/releases/download/GlobalPersistSwapkey-2.0/GlobalPersistSwapkey_exe.7z) or ![py](https://github.com/NightLancer/ScriptTools/releases/download/GlobalPersistSwapkey-2.0/GlobalPersistSwapkey_py.zip) release package.
* Extract archive's content inside any stable path(folder) that won't be renamed/moved.
  - To use swaplock feature, copy `SwapLock.ini` inside needed `Mods` folder.
* Run `Add Context-menu command.bat` to register commands [ `-a`]<br>
  - (To delete commands run `Delete Context-menu command.bat`) [ `-d`]<br>

## Usage:
- Set desired mod variation in-game and press `F10`
- Open mod folder, then press either of:
  - `RMB` -> "SaveSwapkeys"<br>
    ![subm](https://github.com/user-attachments/assets/10eb2eea-328f-462b-bf84-305d2852ba5e)
  - `Shift-RMB` -> "Save&Lock Swapkeys"<br>
    ![subm2](https://github.com/user-attachments/assets/23e6dfe6-fd26-499b-8552-6db64a68e110)
* `SaveSwapkeys` – looks for all `.ini` files inside given mod folder (skipping `DISABLED`) and sets new swapvalues<br>
  ![disp](https://github.com/user-attachments/assets/65df97bd-cbd9-4444-9d84-4a060099c047)
* `Save&Lock Swapkeys` – saves and additionally locks swapkeys behind master keys(`\`, `Shift-Backspace`)
   <img width="520" height="182" src="https://github.com/user-attachments/assets/c92bf4d7-d271-4001-af96-78e89dcb6dc3" />
* In-game, press `\` or `Shift-Backspace` to toggle swaps lock state. Keys can be edited inside `SwapLock.ini`.<br>
  Information about lock state will be displayed for 2 seconds upon change.<br>
  ![4](https://github.com/user-attachments/assets/ca153b7c-ed35-45ed-b56d-fdca782a5643)<br>

Both py/exe versions can be used on standalone launching inside mod folder. Upon locking swapkeys, backup of original ini will be created.<br>
To restore the backed-up version, run SwapLock with `-r` parameter from console within the needed folder(s).<br>
Symlinked Mods folders are supported in py version by adding relevant `d3dx_user.ini` path to the `master_ini_paths` list.<br>
