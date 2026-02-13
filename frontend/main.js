/**
 * JARVIS - Electron Main Process
 */
const { app, BrowserWindow, ipcMain, globalShortcut, Tray, Menu, nativeImage } = require('electron');
const path = require('path');
const { spawn } = require('child_process');

let mainWindow;
let tray;
let pythonProcess;

// ===== PYTHON BACKEND =====
function startPythonBackend() {
    const pythonPath = process.platform === 'win32' ? 'python' : 'python3';
    const scriptPath = path.join(__dirname, '..', 'backend', 'main.py');

    pythonProcess = spawn(pythonPath, [scriptPath], {
        cwd: path.join(__dirname, '..', 'backend'),
        env: { ...process.env },
        stdio: ['pipe', 'pipe', 'pipe']
    });

    pythonProcess.stdout.on('data', (data) => {
        console.log(`[JARVIS Backend] ${data}`);
    });

    pythonProcess.stderr.on('data', (data) => {
        console.error(`[JARVIS Backend Error] ${data}`);
    });

    pythonProcess.on('close', (code) => {
        console.log(`[JARVIS Backend] Process exited with code ${code}`);
    });

    console.log('Python backend starting...');
}

// ===== MAIN WINDOW =====
function createWindow() {
    mainWindow = new BrowserWindow({
        width: 1400,
        height: 900,
        minWidth: 900,
        minHeight: 600,
        frame: false,
        transparent: false,
        backgroundColor: '#0a0e17',
        titleBarStyle: 'hidden',
        titleBarOverlay: {
            color: '#0a0e17',
            symbolColor: '#00d4ff',
            height: 35
        },
        webPreferences: {
            preload: path.join(__dirname, 'preload.js'),
            contextIsolation: true,
            enableRemoteModule: false,
            nodeIntegration: false
        },
        icon: path.join(__dirname, 'icon.png')
    });

    mainWindow.loadFile('index.html');

    // Open DevTools in development
    if (process.argv.includes('--dev')) {
        mainWindow.webContents.openDevTools();
    }

    mainWindow.on('closed', () => {
        mainWindow = null;
    });

    // Prevent close, minimize to tray
    mainWindow.on('close', (event) => {
        if (!app.isQuitting) {
            event.preventDefault();
            mainWindow.hide();
        }
    });
}

// ===== SYSTEM TRAY =====
function createTray() {
    tray = new Tray(
        nativeImage.createFromPath(
            path.join(__dirname, 'icon.png')
        ).resize({ width: 16, height: 16 })
    );

    const contextMenu = Menu.buildFromTemplate([
        {
            label: 'Show JARVIS',
            click: () => mainWindow.show()
        },
        {
            label: 'Voice Mode',
            click: () => {
                mainWindow.show();
                mainWindow.webContents.send('activate-voice');
            }
        },
        { type: 'separator' },
        {
            label: 'Quit',
            click: () => {
                app.isQuitting = true;
                app.quit();
            }
        }
    ]);

    tray.setToolTip('J.A.R.V.I.S AI Assistant');
    tray.setContextMenu(contextMenu);

    tray.on('click', () => {
        mainWindow.isVisible() ? mainWindow.hide() : mainWindow.show();
    });
}

// ===== GLOBAL SHORTCUTS =====
function registerShortcuts() {
    // Alt+J to show/hide JARVIS
    globalShortcut.register('Alt+J', () => {
        if (mainWindow.isVisible()) {
            mainWindow.hide();
        } else {
            mainWindow.show();
            mainWindow.focus();
        }
    });

    // Alt+V for voice mode
    globalShortcut.register('Alt+V', () => {
        mainWindow.show();
        mainWindow.focus();
        mainWindow.webContents.send('activate-voice');
    });

    // Alt+S for screenshot
    globalShortcut.register('Alt+S', () => {
        mainWindow.webContents.send('take-screenshot');
    });
}

// ===== IPC HANDLERS =====
ipcMain.on('minimize-window', () => mainWindow.minimize());
ipcMain.on('maximize-window', () => {
    mainWindow.isMaximized() ? mainWindow.unmaximize() : mainWindow.maximize();
});
ipcMain.on('close-window', () => mainWindow.hide());

// ===== APP LIFECYCLE =====
app.whenReady().then(() => {
    startPythonBackend();

    // Wait for backend to start
    setTimeout(() => {
        createWindow();
        createTray();
        registerShortcuts();
    }, 2000);
});

app.on('window-all-closed', () => {
    if (process.platform !== 'darwin') {
        app.quit();
    }
});

app.on('before-quit', () => {
    if (pythonProcess) {
        pythonProcess.kill();
    }
});

app.on('will-quit', () => {
    globalShortcut.unregisterAll();
});

app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
        createWindow();
    }
});