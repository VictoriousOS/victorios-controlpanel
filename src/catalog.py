# SPDX-License-Identifier: GPL-3.0-or-later
"""VictoriOS Control Panel catalog: Windows VictoriOS Control Panel structure mapped onto
KDE settings modules (KCMs) and Linux tools.

Actions (strings):
  kcm:<name>        open one settings module in its own window (kcmshell6); on X11 the
                    <name>_x11 variant is used when it exists
  settings:<name>   open full System Settings at that module
  app:<cmd ...>     run a program
  page:<id>         internal page (a category id, "sysinfo", "admintools", "classic")
  native:<id>[#tab] native Windows-style applet dialog (applets/), e.g. native:power#buttons
  a|b               fallback chain: the first available action is used
Anything whose module/program isn't installed is hidden automatically.
"""
from dataclasses import dataclass, field
import distro


@dataclass
class Task:
    """A blue task link: its text and the action it opens."""
    label: str
    action: str


@dataclass
class Applet:
    """A Control Panel item: green title link (+ description, task links) on its category's
    page, a tile in Classic View, and a search result (name, description, keywords, tasks)."""
    id: str
    name: str
    icon: str
    action: str
    category: str
    description: str = ""
    tasks: list = field(default_factory=list)
    keywords: str = ""


@dataclass
class Category:
    """A home page category; its page lists the applets whose `category` is its id."""
    id: str
    name: str
    icon: str
    tasks: list = field(default_factory=list)   # shown under the heading on the home page
    hidden: bool = False                       # pages that aren't on the home page
    describe: bool = False                     # show each applet's description on its page
    subtitle: str = ""                         # explanation under the page heading
    parent: str = ""                           # hidden pages: the category they belong to


T = Task      # short alias for the tables below

# VictoriOS's own tools; each falls back to KDE's equivalent where it isn't installed.
# (Both command names are listed while the Winnux packages are being renamed.)
START_MENU_SETTINGS = "app:victorios-startmenu-settings|app:winnux-startmenu-settings"
UAC_SETTINGS = "app:vic-uac-settings|app:victorios-uac-settings|app:winnux-uac-settings"
SETUP_PROGRAMS = "app:victorios-programs-and-features|app:winnux-programs-and-features"
UPDATE = "app:plasma-discover --mode Update"

# Windows 7's eight categories, in its order (two columns: the first four on the left).
CATEGORIES = [
    Category("system", "System and Security", "preferences-security", [
        T("Review your computer's status", "page:sysinfo"),
        T("Back up your computer", "page:backup"),
        T("Check for updates", UPDATE),
    ]),
    Category("network", "Network and Internet", "preferences-system-network", [
        T("View network status and tasks", "native:network|kcm:kcm_networkmanagement"),
        T("Choose file sharing options", "page:sharing"),
    ]),
    Category("hardware", "Hardware and Sound", "preferences-desktop-peripherals", [
        T("View devices and printers", "page:devices"),
        T("Add a device", "kcm:kcm_bluetooth"),
    ]),
    Category("programs", "Programs", "system-software-install", [
        T("Uninstall a program", "native:programs|" + SETUP_PROGRAMS + "|app:plasma-discover --mode Installed"),
        T("Get programs", "app:plasma-discover"),
        T(f"Turn {distro.NAME} features on or off", "app:victorios-hub"),
    ]),
    Category("users", "User Accounts and Family Safety", "system-users", [
        T("Add or remove user accounts", "native:useraccounts#manage|kcm:kcm_users"),
        T("Change your password", "native:useraccounts#password|kcm:kcm_users"),
    ]),
    Category("appearance", "Appearance and Personalization", "preferences-desktop-theme", [
        T("Change the theme", "kcm:kcm_lookandfeel"),
        T("Turn dark mode on or off", "app:victorios-hub --page themes|kcm:kcm_colors"),
        T("Change desktop background", "native:background|kcm:kcm_wallpaper"),
        T("Adjust screen resolution", "native:display|kcm:kcm_kscreen"),
    ]),
    Category("clock", "Clock, Language, and Region", "preferences-desktop-locale", [
        T("Change keyboards or other input methods", "native:keyboard#languages|kcm:kcm_keyboard"),
        T("Change display language", "native:region#languages|kcm:kcm_regionandlang"),
    ]),
    Category("access", "Ease of Access", "preferences-desktop-accessibility", [
        T(f"Let {distro.NAME} suggest settings", "kcm:kcm_access"),
        T("Optimize visual display", "kcm:kcm_access"),
    ]),
    Category("admintools", "Administrative Tools", "preferences-system-services",
             hidden=True, describe=True, parent="system"),
    Category("personalize", "Personalization", "preferences-desktop-theme", hidden=True, describe=True,
             subtitle="Change the visuals and sounds on your computer", parent="appearance"),
]

APPLETS = [
    # --- System and Security ------------------------------------------------------------
    Applet("welcome", "Getting Started", "plasma-welcome", "app:plasma-welcome", "system",
           f"Get started with {distro.NAME}", [
               T(f"Get started with {distro.NAME}", "app:plasma-welcome"),
           ], "welcome tour introduction getting started"),
    Applet("uac", "User Account Control", "preferences-security", UAC_SETTINGS, "system",
           "Choose when you are asked before changes are made to your computer", [
               T("Change User Account Control settings", UAC_SETTINGS),
           ], "uac user account control administrator elevation password prompt sudo polkit"),
    Applet("firewall", f"{distro.NAME} Firewall", "preferences-security-firewall", "kcm:kcm_firewall", "system",
           "Protect your computer from unwanted network connections", [
               T("Check firewall status", "kcm:kcm_firewall"),
               T("Allow a program through the firewall", "kcm:kcm_firewall"),
           ], "windows firewall firewall ufw ports"),
    Applet("system", "System", "computer", "page:sysinfo", "system",
           "View basic information about your computer", [
               T("View amount of RAM and processor speed", "page:sysinfo"),
               T("See the name of this computer", "page:sysinfo"),
               T("Change the computer name", "native:sysprops"),
               T("Device Manager", "app:kinfocenter"),
           ], "system information computer name processor memory ram about"),
    Applet("update", f"{distro.NAME} Update", "system-software-update", UPDATE, "system",
           "Check for and install software and security updates", [
               T("Turn automatic updating on or off", "kcm:kcm_updates"),
               T("Check for updates", UPDATE),
               T("View installed updates", UPDATE),
           ], "windows update updates upgrade patches security"),
    Applet("power", "Power Options", "preferences-system-power-management",
           "native:power|kcm:kcm_powerdevilprofilesconfig", "system",
           "Conserve energy or maximize performance", [
               T("Require a password when the computer wakes", "kcm:kcm_screenlocker"),
               T("Change what the power buttons do", "native:power#buttons|kcm:kcm_powerdevilprofilesconfig"),
               T("Change when the computer sleeps", "native:power|kcm:kcm_powerdevilprofilesconfig"),
           ], "power battery sleep hibernate energy laptop lid"),
    Applet("backup", "Backup and Restore", "preferences-system-backup", "page:backup", "system",
           "Back up files or restore your computer to an earlier point", [
               T("Back up your computer", "kcm:kcm_kup"),
               T("Restore files from backup", "kcm:kcm_kup"),
               T("Restore your computer to an earlier time", "app:timeshift-launcher"),
           ], "backup restore system restore snapshot timeshift kup recovery"),
    Applet("admintools", "Administrative Tools", "preferences-system-services", "page:admintools", "system",
           "Manage your computer's disks, logs, scheduled tasks and services", [
               T("Free up disk space", "app:filelight"),
               T("Manage disks and partitions", "app:partitionmanager"),
               T("Schedule tasks", "kcm:kcm_cron"),
               T("View event logs", "app:ksystemlog"),
           ], "administrative tools admin management"),
    Applet("performance", "Performance Information and Tools", "preferences-system-performance",
           "app:plasma-systemmonitor", "system", "See what is using your computer's resources", [
               T("Open Task Manager", "app:plasma-systemmonitor"),
               T("Free up disk space", "app:filelight"),
           ], "task manager performance cpu memory processes system monitor"),
    Applet("indexing", "Indexing Options", "preferences-desktop-baloo", "kcm:kcm_baloofile", "system",
           f"Change how {distro.NAME} indexes files for faster searching", [], "search index baloo files"),
    Applet("search", "Search", "preferences-desktop-search", "kcm:kcm_plasmasearch", "system",
           "Choose what the Start menu and KRunner search", [], "search krunner"),
    Applet("notifications", "Notifications", "preferences-desktop-notification", "kcm:kcm_notifications", "system",
           "Choose which notifications you see", [], "notifications action center messages"),
    Applet("firmware", "Firmware Security", "preferences-security", "kcm:kcm_firmware_security", "system",
           "Check Secure Boot and firmware security", [], "secure boot firmware tpm"),
    Applet("feedback", "Feedback", "preferences-desktop-feedback", "kcm:kcm_feedback", "system",
           "Usage statistics sent to KDE", [], "feedback telemetry privacy"),
    Applet("allsettings", "All KDE Settings", "preferences-system", "app:systemsettings", "system",
           "Every setting, in KDE's System Settings", [], "system settings all kde"),

    # --- Administrative Tools (page) -------------------------------------------------
    Applet("eventviewer", "Event Viewer", "preferences-log", "app:ksystemlog", "admintools",
           "View system logs and error messages", [], "event viewer logs journal errors"),
    Applet("taskscheduler", "Task Scheduler", "preferences-system-time", "kcm:kcm_cron", "admintools",
           "Run programs automatically at set times", [], "task scheduler cron scheduled tasks"),
    Applet("diskmgmt", "Disk Management", "drive-harddisk", "app:partitionmanager", "admintools",
           "Create, format and resize partitions", [], "disk management partitions format drives"),
    Applet("diskcleanup", "Disk Cleanup", "drive-harddisk", "app:filelight", "admintools",
           "See what is using space on your disks", [], "disk cleanup space usage"),
    Applet("diskhealth", "Disk Health", "preferences-smart-status", "kcm:kcm_disks", "admintools",
           "Monitor your disks for problems (SMART)", [], "disk health smart failure"),
    Applet("taskmanager", "Task Manager", "utilities-system-monitor", "app:plasma-systemmonitor", "admintools",
           "See running programs and resource usage", [], "task manager processes end task"),
    Applet("services", "Background Services", "preferences-system-session-services", "kcm:kcm_kded", "admintools",
           "Turn desktop background services on or off", [], "services background daemons"),
    Applet("startup", "Startup Programs", "preferences-system-startup", "kcm:kcm_autostart", "admintools",
           "Choose which programs start when you log on", [], "startup autostart msconfig"),
    Applet("sysinfo", "System Information", "help-about", "app:kinfocenter", "admintools",
           "Detailed information about your hardware", [], "msinfo system information hardware"),

    # --- Network and Internet ---------------------------------------------------------------
    Applet("netcenter", "Network and Sharing Center", "preferences-system-network-connection",
           "native:network|kcm:kcm_networkmanagement", "network", "Connect to networks and manage connections", [
               T("View network status and tasks", "native:network|kcm:kcm_networkmanagement"),
               T("Connect to a network", "kcm:kcm_networkmanagement"),
               T("View network computers and devices", "app:dolphin remote:/"),
               T("Set up a mobile hotspot", "kcm:kcm_mobile_hotspot"),
           ], "network wifi wireless ethernet vpn connections"),
    Applet("sharing", "File Sharing", "preferences-system-network-share-windows", "page:sharing", "network",
           "Share folders with other computers on your network", [
               T("Share a folder", "app:dolphin"),
               T("See who is using your shared folders", "kcm:kcm_samba"),
           ], "file sharing samba smb share folder network windows homegroup"),
    Applet("internet", "Internet Options", "preferences-system-network", "kcm:kcm_proxy", "network",
           "Proxy settings and your default web browser", [
               T("Change your homepage", "app:x-www-browser about:preferences"),
               T("Change proxy settings", "kcm:kcm_proxy"),
               T("Change your default web browser", "native:defaults|kcm:kcm_componentchooser"),
               T("Web search shortcuts", "kcm:kcm_webshortcuts"),
           ], "internet options proxy browser homepage"),
    Applet("phone", "Phone and Devices", "preferences-kde-connect", "app:kdeconnect-app", "network",
           "Connect your phone (KDE Connect)", [], "phone android iphone kde connect sms"),

    # --- Hardware and Sound -------------------------------------------------------------------
    Applet("devices", "Devices and Printers", "preferences-devices-printer", "page:devices", "hardware",
           "Add and manage devices and printers", [
               T("Add a device", "kcm:kcm_bluetooth"),
               T("Add a printer", "kcm:kcm_printer_manager"),
               T("Mouse", "native:mouse|kcm:kcm_mouse"),
               T("Device Manager", "app:kinfocenter"),
           ], "devices printers printing scanner bluetooth add device"),
    Applet("autoplay", "AutoPlay", "preferences-desktop-multimedia", "native:autoplay|kcm:kcm_solid_actions", "hardware",
           "Choose what happens when you insert a disc or USB drive", [
               T("Change default settings for media or devices", "native:autoplay|kcm:kcm_solid_actions"),
               T("Play CDs or other media automatically", "native:autoplay|kcm:kcm_device_automounter"),
           ], "autoplay usb removable cd dvd automount"),
    Applet("sound", "Sound", "preferences-desktop-sound", "native:sound|kcm:kcm_pulseaudio", "hardware",
           "Change speakers, microphones and volume", [
               T("Adjust system volume", "native:sound|kcm:kcm_pulseaudio"),
               T("Change system sounds", "native:sound#sounds|kcm:kcm_soundtheme"),
               T("Manage audio devices", "native:sound|kcm:kcm_pulseaudio"),
           ], "sound audio volume speakers microphone headphones"),
    Applet("power-hw", "Power Options", "preferences-system-power-management",
           "native:power|kcm:kcm_powerdevilprofilesconfig", "hardware", "Battery and sleep settings", [
               T("Change power-saving settings", "native:power|kcm:kcm_powerdevilprofilesconfig"),
               T("Change what the power buttons do", "native:power#buttons|kcm:kcm_powerdevilprofilesconfig"),
               T("Change when the computer sleeps", "native:power|kcm:kcm_powerdevilprofilesconfig"),
           ], "power battery sleep"),
    Applet("display-hw", "Display", "preferences-desktop-display", "native:display|kcm:kcm_kscreen", "hardware",
           "Resolution, scaling, refresh rate and multiple monitors", [
               T("Make text and other items larger or smaller", "native:display#textsize|kcm:kcm_kscreen"),
               T("Adjust screen resolution", "native:display|kcm:kcm_kscreen"),
               T("Connect to an external display", "native:display|kcm:kcm_kscreen"),
           ], "display monitor resolution scaling dpi refresh"),
    Applet("mouse", "Mouse", "preferences-desktop-mouse", "native:mouse|kcm:kcm_mouse", "hardware",
           "Change button, pointer and scrolling settings", [
               T("Change mouse settings", "native:mouse|kcm:kcm_mouse"),
               T("Change how the mouse pointer looks", "native:mouse#pointers|kcm:kcm_cursortheme"),
               T("Change the double-click speed", "native:mouse#buttons|kcm:kcm_mouse"),
           ], "mouse pointer cursor double-click scrolling"),
    Applet("keyboard", "Keyboard", "preferences-desktop-keyboard", "native:keyboard|kcm:kcm_keyboard", "hardware",
           "Layouts, repeat rate and NumLock", [
               T("Change keyboard layout", "native:keyboard#languages|kcm:kcm_keyboard"),
               T("Change the repeat rate", "native:keyboard#speed|kcm:kcm_keyboard"),
               T("Change keyboard shortcuts", "kcm:kcm_keys"),
           ], "keyboard layout language numlock"),
    Applet("shortcuts", "Keyboard Shortcuts", "preferences-desktop-keyboard-shortcuts", "kcm:kcm_keys", "hardware",
           "Change keyboard shortcuts", [], "shortcuts hotkeys"),
    Applet("touchpad", "Touchpad", "preferences-desktop-touchpad", "kcm:kcm_touchpad", "hardware",
           "Tap-to-click, scrolling and gestures", [], "touchpad trackpad tap"),
    Applet("bluetooth", "Bluetooth Devices", "preferences-system-bluetooth", "kcm:kcm_bluetooth", "hardware",
           "Pair headphones, mice, phones and other devices", [
               T("Add a Bluetooth device", "kcm:kcm_bluetooth"),
           ], "bluetooth pair headphones"),
    Applet("gamecontrollers", "Game Controllers", "preferences-desktop-gaming", "kcm:kcm_gamecontroller", "hardware",
           "Test and configure joysticks and gamepads", [], "gamepad joystick controller"),
    Applet("tablet", "Pen and Touch", "preferences-desktop-tablet", "kcm:kcm_tablet", "hardware",
           "Drawing tablets and pens", [], "tablet pen wacom touch"),
    Applet("cameras", "Scanners and Cameras", "preferences-devices-scanner", "kcm:kcm_kamera", "hardware",
           "Digital cameras", [], "camera scanner"),
    Applet("thunderbolt", "Thunderbolt", "preferences-desktop-thunderbolt", "kcm:kcm_bolt", "hardware",
           "Authorize Thunderbolt devices", [], "thunderbolt"),

    # --- Programs ---------------------------------------------------------------------------------
    Applet("programs", "Programs and Features", "system-software-install",
           "native:programs|" + SETUP_PROGRAMS + "|app:plasma-discover --mode Installed",
           "programs", "Uninstall or change programs on your computer", [
               T("Uninstall a program", "native:programs|" + SETUP_PROGRAMS + "|app:plasma-discover --mode Installed"),
               T("Change or repair a program", SETUP_PROGRAMS),
               T("View installed updates", UPDATE),
               T(f"Turn {distro.NAME} features on or off", "app:victorios-hub"),
               T("Run programs made for previous versions of Windows", "app:winecfg"),
           ], "programs and features uninstall add remove programs apps installed repair "
              "optional features turn on off steam gaming drivers wine android"),
    Applet("defaults", "Default Programs", "preferences-desktop-default-applications",
           "native:defaults|kcm:kcm_componentchooser", "programs",
           f"Choose the programs {distro.NAME} uses by default", [
               T("Change default programs", "native:defaults|kcm:kcm_componentchooser"),
               T("Make a file type always open in a specific program", "kcm:kcm_filetypes"),
           ], "default programs browser email file associations open with"),
    Applet("getprograms", "Get Programs", "plasma-discover", "app:plasma-discover", "programs",
           "Find and install new programs", [
               T("Get new programs online", "app:plasma-discover"),
           ], "install software store apps get programs discover"),
    Applet("startup-prog", "Startup Programs", "preferences-system-startup", "kcm:kcm_autostart", "programs",
           "Choose which programs start when you log on", [], "startup autostart"),
    Applet("permissions", "App Permissions", "preferences-security", "kcm:kcm_app-permissions|kcm:kcm_flatpak",
           "programs", "Control what Flatpak and snap apps are allowed to do", [], "flatpak snap permissions sandbox"),
    Applet("wine", "Windows Programs", "wine", "app:winecfg", "programs",
           "Settings for running Windows programs (Wine)", [
               T("Configure Windows program support", "app:winecfg"),
           ], "wine windows exe programs compatibility"),
    Applet("sources", "Software Sources", "system-software-update", "app:software-properties-qt", "programs",
           "Choose where updates and programs come from", [
               T("Find additional drivers", "app:software-properties-qt --open-tab=4"),
           ], "repositories sources ppa drivers"),

    # --- User Accounts and Family Safety ---------------------------------------------------------------
    Applet("accounts", "User Accounts", "system-users", "native:useraccounts|kcm:kcm_users", "users",
           "Change your account picture, name and password", [
               T("Change your account picture", "native:useraccounts#picture|kcm:kcm_users"),
               T("Add or remove user accounts", "native:useraccounts#manage|kcm:kcm_users"),
               T("Change your password", "native:useraccounts#password|kcm:kcm_users"),
               T("Change your account type", "native:useraccounts#type|kcm:kcm_users"),
           ], "user accounts password picture add user administrator"),
    Applet("passwords", "Credential Manager", "preferences-desktop-user-password", "app:kwalletmanager5", "users",
           "Manage saved passwords (KDE Wallet)", [
               T("Manage saved passwords", "app:kwalletmanager5"),
               T("Wallet settings", "kcm:kcm_kwallet5"),
           ], "passwords credential manager wallet keyring"),
    Applet("logonscreen", "Logon Screen", "preferences-system-login", "kcm:kcm_sddm", "users",
           "Change the logon screen and automatic logon", [
               T("Log on automatically", "kcm:kcm_sddm"),
           ], "login logon screen sddm autologin"),
    Applet("session", "Log On and Log Off", "preferences-system-session-services", "kcm:kcm_smserver", "users",
           "What happens when you log on, log off or shut down", [], "session logoff shutdown restore"),

    # --- Appearance and Personalization -------------------------------------------------------------
    Applet("personalization", "Personalization", "preferences-desktop-theme", "page:personalize", "appearance",
           "Change the look of your desktop", [
               T("Change the theme", "kcm:kcm_lookandfeel"),
               T("Turn dark mode on or off", "app:victorios-hub --page themes|kcm:kcm_colors"),
               T("Change desktop background", "native:background|kcm:kcm_wallpaper"),
               T("Change window glass colors", "native:windowcolor|kcm:kcm_colors"),
               T("Change sound effects", "native:sound#sounds|kcm:kcm_soundtheme"),
               T("Change screen saver", "native:screensaver|kcm:kcm_screenlocker"),
           ], "personalization theme background wallpaper colors dark mode light mode night"),
    Applet("display", "Display", "preferences-desktop-display", "native:display|kcm:kcm_kscreen", "appearance",
           "Resolution, scaling, refresh rate and multiple monitors", [
               T("Make text and other items larger or smaller", "native:display#textsize|kcm:kcm_kscreen"),
               T("Adjust screen resolution", "native:display|kcm:kcm_kscreen"),
               T("Reduce blue light at night", "kcm:kcm_nightlight"),
           ], "display monitor resolution scaling dpi refresh night light"),
    Applet("startmenu", "Taskbar and Start Menu", "preferences-desktop-plasma",
           START_MENU_SETTINGS + "|kcm:kcm_workspace", "appearance",
           "Customize the Start menu and the taskbar", [
               T("Customize the Start menu", START_MENU_SETTINGS + "|kcm:kcm_plasmasearch"),
               T("Customize icons on the taskbar", "native:notifyicons|kcm:kcm_notifications"),
               T("Change what the Windows key does", START_MENU_SETTINGS),
           ], "taskbar start menu panel notification area windows key super"),
    Applet("folderoptions", "Folder Options", "folder", "native:folderoptions|kcm:kcm_desktoppaths", "appearance",
           "Hidden files, single or double click, and how folders look", [
               T("Specify single- or double-click to open", "native:folderoptions#general|kcm:kcm_workspace"),
               T("Show hidden files and folders", "native:folderoptions#view|app:dolphin"),
               T("Change where personal folders are stored", "kcm:kcm_desktoppaths"),
           ], "folder options documents pictures downloads explorer hidden files"),
    Applet("fonts", "Fonts", "preferences-desktop-font", "kcm:kcm_fontinst", "appearance",
           "Install, remove and preview fonts", [
               T("Preview, delete, or show and hide fonts", "kcm:kcm_fontinst"),
               T("Change font settings", "kcm:kcm_fonts"),
           ], "fonts font size cleartype"),
    Applet("windowcolor", "Window Color and Appearance", "preferences-desktop-color",
           "native:windowcolor|kcm:kcm_kwin_effects", "appearance", "Glass, transparency and window effects", [
               T("Change the color of windows", "native:windowcolor|kcm:kcm_colors"),
               T("Change window effects", "kcm:kcm_kwin_effects"),
               T("Change window borders and buttons", "kcm:kcm_kwindecoration"),
               T("Change application style", "kcm:kcm_style"),
           ], "aero glass transparency window color effects"),
    Applet("windows", "Window Behavior", "preferences-system-windows-actions", "kcm:kcm_kwinoptions", "appearance",
           "Snapping, focus and title bar actions", [
               T("Window snapping and title bar actions", "kcm:kcm_kwinoptions"),
               T("Change Alt+Tab", "kcm:kcm_kwintabbox"),
               T("Rules for specific windows", "kcm:kcm_kwinrules"),
           ], "windows snap focus alt tab aero snap"),
    Applet("notifyicons", "Notification Area Icons", "preferences-desktop-notification", "native:notifyicons",
           "appearance", "Choose which icons appear next to the clock", [
               T("Hide inactive icons", "native:notifyicons"),
               T("Turn system icons on or off", "native:notifyicons"),
           ], "tray notification area icons system tray hide show volume network power battery"),
    Applet("icons", "Icons", "preferences-desktop-icons", "kcm:kcm_icons", "appearance",
           "Change the icon theme", [], "icons"),
    Applet("desktops", "Virtual Desktops", "preferences-desktop", "kcm:kcm_kwin_virtualdesktops", "appearance",
           "Use several desktops", [], "virtual desktops workspaces"),
    Applet("bootscreen", "Startup Screen", "preferences-system-splash", "kcm:kcm_plymouth", "appearance",
           "Change the boot and loading screens", [
               T("Change the boot screen", "kcm:kcm_plymouth"),
               T("Change the loading screen after logon", "kcm:kcm_splashscreen"),
           ], "boot splash plymouth startup"),
    Applet("animations", "Animations", "preferences-desktop-effects", "kcm:kcm_animations", "appearance",
           "Speed and style of animations", [], "animations speed"),
    Applet("easeofaccess-ap", "Ease of Access Center", "preferences-desktop-accessibility", "kcm:kcm_access",
           "appearance", "Make your computer easier to see, hear and use", [
               T("Turn on easy access keys", "kcm:kcm_access"),
               T("Use screen reader", "kcm:kcm_access"),
           ], "accessibility"),

    # --- Personalization (hub page) -----------------------------------------------------------------
    Applet("p-theme", "Theme", "preferences-desktop-theme-global", "kcm:kcm_lookandfeel", "personalize",
           "Change the visuals and sounds at one time: background, window color, sounds and screen saver."),
    Applet("p-background", "Desktop Background", "preferences-desktop-wallpaper",
           "native:background|kcm:kcm_wallpaper", "personalize",
           "Choose from available backgrounds or colors, or use one of your own pictures to decorate the desktop."),
    Applet("p-windowcolor", "Window Color", "preferences-desktop-color",
           "native:windowcolor|kcm:kcm_colors", "personalize",
           "Fine tune the color and style of your windows."),
    Applet("p-sounds", "Sounds", "preferences-desktop-sound", "native:sound#sounds|kcm:kcm_soundtheme", "personalize",
           "Change which sounds are heard when you do everything from getting e-mail to emptying your Recycle Bin."),
    Applet("p-screensaver", "Screen Saver", "preferences-desktop-screensaver",
           "native:screensaver|kcm:kcm_screenlocker", "personalize",
           "Choose when your screen locks and what it shows."),
    Applet("p-desktopicons", "Desktop Icons", "user-desktop", "native:desktopicons", "personalize",
           "Choose which icons, such as Computer and Recycle Bin, appear on the desktop."),
    Applet("p-pointers", "Mouse Pointers", "preferences-desktop-cursors", "native:mouse#pointers|kcm:kcm_cursortheme",
           "personalize", "Pick a different mouse pointer. You can also change how the mouse pointer looks."),

    # --- Clock, Language, and Region -------------------------------------------------------------------
    Applet("datetime", "Date and Time", "preferences-system-time", "native:datetime|kcm:kcm_clock", "clock",
           "Set the date, time and time zone", [
               T("Set the time and date", "native:datetime|kcm:kcm_clock"),
               T("Change the time zone", "native:datetime|kcm:kcm_clock"),
               T("Synchronize with an Internet time server", "native:datetime#internettime|kcm:kcm_clock"),
           ], "date time clock time zone ntp"),
    Applet("region", "Region and Language", "preferences-desktop-locale", "native:region|kcm:kcm_regionandlang",
           "clock", "Language, number, currency and date formats", [
               T("Change the date, time, or number format", "native:region#formats|kcm:kcm_regionandlang"),
               T("Change display language", "native:region#languages|kcm:kcm_regionandlang"),
               T("Change keyboards or other input methods", "native:keyboard#languages|kcm:kcm_keyboard"),
           ], "language region locale formats currency"),
    Applet("spelling", "Spell Checking", "tools-check-spelling", "kcm:kcmspellchecking", "clock",
           "Dictionaries and spell checking", [], "spelling dictionary"),

    # --- Ease of Access ------------------------------------------------------------------------------------
    Applet("easeofaccess", "Ease of Access Center", "preferences-desktop-accessibility", "kcm:kcm_access", "access",
           "Make your computer easier to see, hear and use", [
               T(f"Let {distro.NAME} suggest settings", "kcm:kcm_access"),
               T("Optimize visual display", "kcm:kcm_access"),
               T("Use the on-screen keyboard", "kcm:kcm_virtualkeyboard|kcm:kcm_plasmakeyboard"),
               T("Change how your mouse works", "kcm:kcm_access"),
           ], "accessibility ease of access magnifier sticky keys screen reader"),
    Applet("screenedges", "Screen Edges and Corners", "preferences-desktop-gestures-screenedges",
           "kcm:kcm_kwinscreenedges", "access", "Actions when the mouse touches a screen edge", [],
           "hot corners edges"),
    Applet("speech", "Text to Speech", "preferences-desktop-text-to-speech", "app:jovie", "access",
           "Read text aloud", [], "speech narrator"),
]

# Items listed in two categories (as in Windows 7) share a name with the original; the icon
# views list every name once, and these duplicates are left out of them.
ICONS_EXCLUDE = {"power-hw", "display-hw", "startup-prog", "easeofaccess-ap", "diskcleanup", "taskmanager",
                 "startup", "sysinfo", "p-theme", "p-background", "p-windowcolor", "p-sounds",
                 "p-screensaver", "p-desktopicons", "p-pointers"}
CLASSIC_EXCLUDE = ICONS_EXCLUDE      # the upstream name, for extensions that use it

# Task pages: id -> (title, icon, text, tasks).
PAGES = {
    "devices": ("Devices and Printers", "preferences-devices-printer",
                "Add, remove and set up the devices and printers connected to your computer.", [
                    T("Add a device", "kcm:kcm_bluetooth"),
                    T("Add a printer", "kcm:kcm_printer_manager"),
                    T("Change the default printer", "kcm:kcm_printer_manager"),
                    T("Mouse", "native:mouse|kcm:kcm_mouse"),
                    T("Keyboard", "native:keyboard|kcm:kcm_keyboard"),
                    T("Game controllers", "kcm:kcm_gamecontroller"),
                    T("Scanners and cameras", "kcm:kcm_kamera"),
                    T("Device Manager", "app:kinfocenter"),
                ]),
    "backup": ("Backup and Restore", "preferences-system-backup",
               "Protect your files and your computer by making backups.", [
                   T("Back up files (choose folders, schedule, destination)", "kcm:kcm_kup"),
                   T("Restore files from a backup", "kcm:kcm_kup"),
                   T("Create a restore point (System Restore)", "app:timeshift-launcher"),
                   T("Restore your computer to an earlier time", "app:timeshift-launcher"),
               ]),
    "sharing": ("File Sharing", "preferences-system-network-share-windows",
                "To share a folder with other computers on your network, right-click it in Dolphin, "
                "choose Properties, then the Share tab.", [
                    T("Open Dolphin", "app:dolphin"),
                    T("See who is using your shared folders", "kcm:kcm_samba"),
                    T("Network connections", "kcm:kcm_networkmanagement"),
                ]),
}


def merge_extensions(modules):
    """Merge catalog entries from extension modules (see applets/__init__.py):
    new categories are added after the built-in ones; an applet with an existing id
    replaces the built-in one; PAGES are added/overridden. Entries of the wrong type are
    skipped, so a broken extension can't stop the Control Panel from starting."""
    for m in modules:
        for c in getattr(m, "CATEGORIES", []):
            if not isinstance(c, Category) or any(x.id == c.id for x in CATEGORIES):
                continue
            CATEGORIES.append(c)
        for a in getattr(m, "APPLETS", []):
            if not isinstance(a, Applet):
                continue
            i = next((i for i, x in enumerate(APPLETS) if x.id == a.id), None)
            if i is None:
                APPLETS.append(a)
            else:
                APPLETS[i] = a
        pages = getattr(m, "PAGES", {})
        if isinstance(pages, dict):
            PAGES.update(pages)
