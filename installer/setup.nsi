Unicode True
RequestExecutionLevel user
ManifestDPIAware true
SetCompressor /SOLID lzma
CRCCheck force
Name "Trainz 22 DLSS & Frame Generation Enabler"
Caption "Trainz 22 DLSS & Frame Generation Enabler"
OutFile "Trainz22-DLSS-FG-Enabler-v${VERSION}.exe"
BrandingText "Credits to Khoirul Azkiya (mrkhoirul)"
VIProductVersion "${VERSION}.0"
VIAddVersionKey "ProductName" "Trainz 22 DLSS & Frame Generation Enabler"
VIAddVersionKey "FileDescription" "Trainz 22 DLSS & Frame Generation Enabler"
VIAddVersionKey "FileVersion" "${VERSION}"
VIAddVersionKey "ProductVersion" "${VERSION}"
VIAddVersionKey "LegalCopyright" "Unofficial community project. See included notices."
!include "MUI2.nsh"
!include "nsDialogs.nsh"
!include "LogicLib.nsh"
!include "x64.nsh"
!define MUI_ICON train.ico
!define MUI_HEADERIMAGE
!define MUI_HEADERIMAGE_RIGHT
!define MUI_HEADERIMAGE_BITMAP header.bmp
!define MUI_CUSTOMFUNCTION_ABORT ConfirmExit
Var Dialog
Var Mode
Var Bar
Var Text
Var Busy
Var Root
Var Location
Var RemoveBtn
Var Status
Var Desc
Var Next
Var Hint
AutoCloseWindow true
Page custom Choose Pick
Page custom Execute Finish
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Indonesian"
ShowInstDetails nevershow
Function .onInit
  ${IfNot} ${RunningX64}
    MessageBox MB_ICONSTOP "Gunakan Windows x64."
    Abort
  ${EndIf}
  InitPluginsDir
  SetOutPath "$PLUGINSDIR"
  File "BACA-DULU.txt"
  File Trainz.py
  File manage.py
  File TRS22Owner.dll
  File TRS22Owner.c
  File Jalankan.cmd
  File "LICENSE"
  File "LICENSE-MFG"
  File "NOTICE.md"
  StrCpy $Root ""
  nsExec::ExecToStack /TIMEOUT=9000 `"$WINDIR\Sysnative\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -NonInteractive -Command "$$ErrorActionPreference='SilentlyContinue'; $$s=@((Get-ItemProperty 'HKCU:\Software\Valve\Steam').SteamPath,(Get-ItemProperty 'HKLM:\SOFTWARE\WOW6432Node\Valve\Steam').InstallPath); $$libs=foreach($$b in ($$s | Where-Object {$$_})){ $$b; foreach ($$l in (Get-Content -LiteralPath (Join-Path $$b 'steamapps\libraryfolders.vdf') -Encoding UTF8)){ $$a=$$l.Split([char]34); if($$a.Length -ge 4 -and $$a[1] -eq 'path' -and $$a[3] -like '?:*'){ $$a[3].Replace('\\','\') } } }; $$hits=foreach($$d in $$libs){ $$p=Join-Path $$d 'steamapps\common\Trainz Railroad Simulator 2022'; if(Test-Path -LiteralPath (Join-Path $$p 'TRS22.exe')){$$p} }; $$u=@($$hits | Sort-Object -Unique); if($$u.Count -eq 1){ [IO.File]::WriteAllBytes((Join-Path (Get-Location).Path 'found.txt'),[Text.Encoding]::Unicode.GetBytes($$u[0])) }"`
  Pop $0
  Pop $1
  IfFileExists "$PLUGINSDIR\found.txt" 0 +4
  FileOpen $0 "$PLUGINSDIR\found.txt" r
  FileReadUTF16LE $0 $Root
  FileClose $0
FunctionEnd
Function Guide
  Pop $0
  ExecShell "open" "$SYSDIR\notepad.exe" '"$PLUGINSDIR\BACA-DULU.txt"'
FunctionEnd
Function Choose
  !insertmacro MUI_HEADER_TEXT "Trainz 22 DLSS && Frame Generation Enabler" "Platinum Edition   /   Steam   /   Build 143832   /   v${VERSION}"
  nsDialogs::Create 1018
  Pop $Dialog
  ${If} $Dialog == error
    Abort
  ${EndIf}
  GetDlgItem $Next $HWNDPARENT 1
  ${NSD_CreateLabel} 0 3u 100% 18u ""
  Pop $Status
  CreateFont $0 "Segoe UI" 11 700
  SendMessage $Status ${WM_SETFONT} $0 1
  SetCtlColors $Status 0x105D60 transparent
  ${NSD_CreateLabel} 0 25u 100% 25u ""
  Pop $Desc
  ${NSD_CreateLabel} 0 56u 100% 11u "Folder Trainz 22"
  Pop $0
  ${NSD_CreateText} 0 69u 78% 15u ""
  Pop $Location
  SendMessage $Location ${EM_SETREADONLY} 1 0
  ${NSD_CreateButton} 80% 68u 20% 17u "Pilih..."
  Pop $0
  ${NSD_OnClick} $0 Browse
  ${NSD_CreateLabel} 0 93u 100% 24u "Tutup Trainz dan launcher terlebih dahulu. Python privat dan MFG 1.8.2 diunduh otomatis jika diperlukan."
  Pop $0
  ${NSD_CreateLink} 0 124u 70% 13u "Panduan mod komunitas"
  Pop $0
  ${NSD_OnClick} $0 Guide
  ${NSD_CreateButton} 76% 120u 24% 18u "Remove"
  Pop $RemoveBtn
  ${NSD_OnClick} $RemoveBtn RemoveClick
  Call Refresh
  nsDialogs::Show
FunctionEnd
Function Browse
  Pop $0
  nsDialogs::SelectFolderDialog "Pilih folder berisi TRS22.exe" "$Root"
  Pop $0
  StrCmp $0 error end
  StrCpy $Root $0
  Call Refresh
end:
FunctionEnd
Function Refresh
  ${NSD_SetText} $Location "$Root"
  ShowWindow $RemoveBtn ${SW_HIDE}
  StrCpy $Mode "install"
  SendMessage $Next ${WM_SETTEXT} 0 "STR:Install"
  EnableWindow $Next 0
  StrCmp $Root "" missing
  IfFileExists "$Root\TRS22.exe" 0 missing
  IfFileExists "$Root\TRS22-Community-1.txt" existing
  IfFileExists "$Root\TRS22Owner.dll" existing
  IfFileExists "$Root\TRS22-MFG-143832.state" existing
  IfFileExists "$Root\WINMM.dll" conflict
  IfFileExists "$Root\MFG-Unlocker" conflict
  IfFileExists "$Root\RTXMFG-Streamline" conflict
  IfFileExists "$Root\dxgi.dll" conflict
  IfFileExists "$Root\dinput8.dll" conflict
  IfFileExists "$Root\version.dll" conflict
  IfFileExists "$Root\d3d11.dll" conflict
  IfFileExists "$Root\MFGUnlocker.dll" conflict
  EnableWindow $Next 1
  ${NSD_SetText} $Status "Siap dipasang"
  ${NSD_SetText} $Desc "Install akan menambahkan mod ke folder game. Pastikan versi yang tertera di launcher adalah Platinum build 143832."
  Return
existing:
  StrCpy $Mode "repair"
  SendMessage $Next ${WM_SETTEXT} 0 "STR:Repair"
  EnableWindow $Next 1
  ShowWindow $RemoveBtn ${SW_SHOW}
  ${NSD_SetText} $Status "Instalasi terdeteksi"
  ${NSD_SetText} $Desc "Repair memasang ulang komponen dan mempertahankan pengaturan. Remove melepas mod. Keduanya membuat cadangan."
  Return
missing:
  ${NSD_SetText} $Status "Pilih lokasi game"
  ${NSD_SetText} $Desc "Klik Pilih dan buka folder Steam yang berisi TRS22.exe."
  Return
conflict:
  ${NSD_SetText} $Status "Ada file mod lain"
  ${NSD_SetText} $Desc "Folder ini berisi file yang dapat bentrok. Gunakan petunjuk mod sebelumnya untuk melepasnya sebelum melanjutkan."
FunctionEnd
Function RemoveClick
  Pop $0
  MessageBox MB_YESNO|MB_ICONQUESTION|MB_DEFBUTTON2 "Lepas mod dari $Root? Pengaturan dan file mod disimpan di TRS22-Combo-Backups." IDNO end
  StrCpy $Mode "remove"
  SendMessage $Next ${BM_CLICK} 0 0
end:
FunctionEnd
Function Pick
  IfFileExists "$Root\TRS22.exe" +2 0
  Abort
  ClearErrors
  FileOpen $0 "$PLUGINSDIR\target.txt" w
  FileWriteUTF16LE $0 "$Root"
  FileClose $0
  ${If} ${Errors}
    Abort
  ${EndIf}
FunctionEnd
Function Execute
  !insertmacro MUI_HEADER_TEXT "Trainz 22 DLSS && Frame Generation Enabler" "Sedang memproses permintaan..."
  nsDialogs::Create 1018
  Pop $Dialog
  ${NSD_CreateLabel} 0 6u 100% 27u "Menyiapkan pemeriksaan..."
  Pop $Text
  ${NSD_CreateProgressBar} 0 35u 100% 14u ""
  Pop $Bar
  ${NSD_ProgressBar_SetRange32} $Bar 0 100
  ${NSD_CreateLabel} 0 60u 100% 48u "Jika ada permintaan konfirmasi, lihat jendela CMD. Biarkan installer terbuka sampai proses selesai."
  Pop $Hint
  GetDlgItem $0 $HWNDPARENT 3
  EnableWindow $0 0
  GetDlgItem $0 $HWNDPARENT 1
  SendMessage $0 ${WM_SETTEXT} 0 "STR:Tutup"
  EnableWindow $0 0
  StrCpy $Busy 1
  ClearErrors
  Exec '"$WINDIR\Sysnative\cmd.exe" /D /S /C ""$PLUGINSDIR\Jalankan.cmd" $Mode"'
  ${If} ${Errors}
    StrCpy $Busy 0
    SetErrorLevel 1
    MessageBox MB_ICONSTOP "Command Prompt gagal dibuka."
    Quit
  ${EndIf}
  ${NSD_CreateTimer} Tick 250
  nsDialogs::Show
FunctionEnd
Function Tick
  IfFileExists "$PLUGINSDIR\done" done
  IfFileExists "$PLUGINSDIR\failure" waitfail
  IfFileExists "$PLUGINSDIR\success" waitok
  ClearErrors
  FileOpen $1 "$PLUGINSDIR\stage.txt" r
  IfErrors end
  FileRead $1 $2
  FileClose $1
  StrCmp $2 "" end
  StrCpy $3 $2 3
  IntOp $3 $3 + 0
  ${NSD_ProgressBar_SetPos} $Bar $3
  ${NSD_SetText} $Text "$2"
  Goto end
waitok:
  ${NSD_ProgressBar_SetPos} $Bar 100
  ${NSD_SetText} $Text "Menyelesaikan proses..."
  Goto end
waitfail:
  ${NSD_SetText} $Text "Proses dihentikan. Periksa pesan di CMD lalu tekan satu tombol."
  Goto end
done:
  ${NSD_KillTimer} Tick
  StrCpy $Busy 0
  GetDlgItem $0 $HWNDPARENT 1
  EnableWindow $0 1
  GetDlgItem $0 $HWNDPARENT 2
  EnableWindow $0 0
  IfFileExists "$PLUGINSDIR\success" ok
  SetErrorLevel 1
  IfFileExists "$PLUGINSDIR\error.txt" 0 +5
  FileOpen $1 "$PLUGINSDIR\error.txt" r
  FileReadUTF16LE $1 $2
  FileClose $1
  ${NSD_SetText} $Hint "$2"
  ${NSD_SetText} $Text "Proses tidak selesai. Periksa kembali sebelum menjalankan Trainz."
  Goto end
ok:
  ${NSD_ProgressBar_SetPos} $Bar 100
  ${If} $Mode == "remove"
    ${NSD_SetText} $Text "Mod berhasil dilepas."
    ${NSD_SetText} $Hint "Cadangan disimpan di TRS22-Combo-Backups dalam folder game."
  ${Else}
    ${NSD_SetText} $Text "Pemasangan selesai."
    ${NSD_SetText} $Hint "Buka Trainz dalam mode windowed. Tekan Backspace untuk memeriksa FG On dan Applied 2x sebelum mencoba Alt+Enter."
  ${EndIf}
end:
FunctionEnd
Function Finish
  StrCmp $Busy 1 0 +2
  Abort
FunctionEnd
Function ConfirmExit
  StrCmp $Busy 1 0 exit
  MessageBox MB_YESNO|MB_DEFBUTTON2 "Pastikan CMD sudah berhenti. Tutup installer sekarang?" IDYES exit
  Abort
exit:
FunctionEnd
Section
SectionEnd
