/**
 * JARVIS - Preload Script (Bridge between Electron & Renderer)
 */
const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
    // Window controls
    minimize: () => ipcRenderer.send('minimize-window'),
    maximize: () => ipcRenderer.send('maximize-window'),
    close: () => ipcRenderer.send('close-window'),

    // Voice activation from tray
    onActivateVoice: (callback) => {
        ipcRenderer.on('activate-voice', callback);
    },

    // Screenshot from shortcut
    onTakeScreenshot: (callback) => {
        ipcRenderer.on('take-screenshot', callback);
    }
});