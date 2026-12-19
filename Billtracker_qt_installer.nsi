; Billtracker_qt_installer.nsi
; NSIS script for Billtracker_qt

;--------------------------------
;General

  !ifndef APP_VERSION
    !define APP_VERSION "8.2.0"
  !endif
  !ifndef WIN_VERSION
    !define WIN_VERSION "8.2.0.0"
  !endif

  Name "BillTracker"
  OutFile "dist\BillTracker-${APP_VERSION}-Setup.exe"
  Unicode True
  VIProductVersion "${WIN_VERSION}"
  VIAddVersionKey "FileVersion" "${WIN_VERSION}"
  VIAddVersionKey "ProductName" "BillTracker"
  VIAddVersionKey "CompanyName" "Grouvya"
  VIAddVersionKey "FileDescription" "Personal Bill and Expense Tracker"
  VIAddVersionKey "LegalCopyright" "(c) 2026 Grouvya"

  InstallDir "$LOCALAPPDATA\Programs\BillTracker"

  ;Get installation folder from registry if available
  InstallDirRegKey HKCU "Software\Grouvya\BillTracker" ""

  RequestExecutionLevel user

;--------------------------------
;Interface Settings

  !include "MUI2.nsh"
  !define MUI_ABORTWARNING
  !define MUI_ICON "billtracker.ico"
  !define MUI_UNICON "billtracker.ico"

;--------------------------------
;Pages

  !insertmacro MUI_PAGE_WELCOME
  !insertmacro MUI_PAGE_LICENSE "LICENSE" ; Ensure you have a LICENSE file or comment this out if not
  !insertmacro MUI_PAGE_COMPONENTS
  !insertmacro MUI_PAGE_DIRECTORY
  !insertmacro MUI_PAGE_INSTFILES
  !insertmacro MUI_PAGE_FINISH

  !insertmacro MUI_UNPAGE_WELCOME
  !insertmacro MUI_UNPAGE_CONFIRM
  !insertmacro MUI_UNPAGE_INSTFILES
  !insertmacro MUI_UNPAGE_FINISH

;--------------------------------
;Languages

  !insertmacro MUI_LANGUAGE "English"

;--------------------------------
;Installer Sections

Section "Billtracker" SecDummy

  SetOutPath "$INSTDIR"
  
  File "dist\Billtracker_qt.exe"
  File "billtracker.ico"
  File "billtracker.png"
  File "tray.ico"
  
  ;Store installation folder
  WriteRegStr HKCU "Software\Grouvya\BillTracker" "" $INSTDIR
  
  ;Create uninstaller
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\BillTracker" "DisplayName" "BillTracker"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\BillTracker" "DisplayVersion" "${APP_VERSION}"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\BillTracker" "Publisher" "Grouvya"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\BillTracker" "DisplayIcon" "$INSTDIR\billtracker.ico"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\BillTracker" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegDWORD HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\BillTracker" "NoModify" 1
  WriteRegDWORD HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\BillTracker" "NoRepair" 1
  
  ;Create Shortcuts
  CreateDirectory "$SMPROGRAMS\Billtracker"
  CreateShortcut "$SMPROGRAMS\Billtracker\Billtracker.lnk" "$INSTDIR\Billtracker_qt.exe" "" "$INSTDIR\billtracker.ico" 0
  CreateShortcut "$SMPROGRAMS\Billtracker\Uninstall.lnk" "$INSTDIR\Uninstall.exe"

SectionEnd

Section "Desktop Shortcut" SecDesktop
  CreateShortcut "$DESKTOP\Billtracker.lnk" "$INSTDIR\Billtracker_qt.exe" "" "$INSTDIR\billtracker.ico" 0
SectionEnd

;--------------------------------
;Uninstaller Section

Section "Uninstall"

  Delete "$INSTDIR\Billtracker_qt.exe"
  Delete "$INSTDIR\billtracker.ico"
  Delete "$INSTDIR\billtracker.png"
  Delete "$INSTDIR\tray.ico"
  Delete "$INSTDIR\Uninstall.exe"

  Delete "$SMPROGRAMS\Billtracker\Billtracker.lnk"
  Delete "$SMPROGRAMS\Billtracker\Uninstall.lnk"
  Delete "$DESKTOP\Billtracker.lnk"
  RMDir "$SMPROGRAMS\Billtracker"

  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\BillTracker"
  DeleteRegKey HKCU "Software\Grouvya\BillTracker"

  RMDir "$INSTDIR"

SectionEnd
