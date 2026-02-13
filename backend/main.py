"""
JARVIS Backend Server - FastAPI + WebSocket + OpenRouter
Fixed version - API key loads from ai_engine.py
"""
import asyncio
import json
import os
import sys
import time
from datetime import datetime
from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
import uvicorn

from ai_engine import AIEngine
from pc_controller import PCController
from voice_engine import VoiceEngine
from system_monitor import SystemMonitor

# Fix Windows console encoding
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass
    os.system('chcp 65001 >nul 2>&1')

# ============================================
# CORE MODULES
# ============================================
ai = AIEngine()
pc = PCController()
voice = VoiceEngine()
monitor = SystemMonitor()

# State
connected_clients = []
config = {
    "voice_enabled": True,
    "auto_speak": False,
    "wake_word": "jarvis"
}


# ============================================
# LIFESPAN (Startup + Shutdown)
# ============================================
@asynccontextmanager
async def lifespan(app):
    """Handle startup and shutdown"""
    asyncio.create_task(broadcast_stats())

    # ai_engine.py already loads the key in its __init__
    # Just check if it worked - DO NOT override it
    if ai.api_key and "PASTE" not in ai.api_key:
        print(f"  [OK] API Key ready: {ai.api_key[:25]}...")
    else:
        # Last resort - try environment variable
        env_key = os.getenv("OPENROUTER_API_KEY", "")
        if env_key and "PASTE" not in env_key and len(env_key) > 20:
            ai.api_key = env_key
            print(f"  [OK] API Key from environment: {env_key[:25]}...")
        else:
            print("  [!!] No API key found!")
            print("  [!!] Fix: Edit backend/ai_engine.py line 17")
            print("  [!!] Paste your key from https://openrouter.ai/keys")

    has_key = bool(ai.api_key) and "PASTE" not in ai.api_key
    api_text = "YES" if has_key else "NO"

    print("")
    print("  ==============================================")
    print("  |                                            |")
    print("  |    J.A.R.V.I.S  NEURAL CORE ONLINE        |")
    print("  |                                            |")
    print("  |    Server  : http://127.0.0.1:8765         |")
    print("  |    Socket  : ws://127.0.0.1:8765/ws        |")
    print(f"  |    Model   : {str(ai.model)[:29]:<29}|")
    print(f"  |    API Key : {api_text:<29}|")
    print("  |                                            |")
    print("  ==============================================")
    print("")

    yield

    print("  JARVIS Neural Core offline.")


# ============================================
# APP INITIALIZATION
# ============================================
app = FastAPI(
    title="JARVIS AI Assistant",
    version="4.2.1",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve frontend files for browser mode
frontend_path = os.path.join(os.path.dirname(__file__), '..', 'frontend')
if os.path.exists(frontend_path):
    @app.get("/")
    async def serve_ui():
        index_path = os.path.join(frontend_path, "index.html")
        if os.path.exists(index_path):
            return FileResponse(index_path)
        return {"error": "index.html not found"}

    @app.get("/renderer.js")
    async def serve_renderer():
        js_path = os.path.join(frontend_path, "renderer.js")
        if os.path.exists(js_path):
            return FileResponse(js_path)
        return {"error": "renderer.js not found"}

    @app.get("/styles.css")
    async def serve_styles():
        css_path = os.path.join(frontend_path, "styles.css")
        if os.path.exists(css_path):
            return FileResponse(css_path)
        return {"error": "not found"}


# ============================================
# WEBSOCKET
# ============================================
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connected_clients.append(websocket)

    try:
        has_key = bool(ai.api_key) and "PASTE" not in ai.api_key
        await websocket.send_text(json.dumps({
            "type": "connected",
            "payload": {
                "status": "online",
                "model": ai.get_current_model(),
                "has_api_key": has_key,
                "version": "4.2.1"
            }
        }))
    except Exception as e:
        print(f"  [ERR] Initial send: {e}")

    print(f"  [+] Client connected. Total: {len(connected_clients)}")

    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            msg_type = message.get("type", "")
            payload = message.get("payload", "")

            print(f"  [MSG] {msg_type}")

            try:
                if msg_type == "chat":
                    await handle_chat(websocket, payload)
                elif msg_type == "voice_listen":
                    await handle_voice_listen(websocket)
                elif msg_type == "voice_speak":
                    await handle_voice_speak(payload)
                elif msg_type == "command":
                    await handle_command(websocket, payload)
                elif msg_type == "system_stats":
                    await handle_system_stats(websocket)
                elif msg_type == "set_api_key":
                    await handle_set_api_key(websocket, payload)
                elif msg_type == "set_model":
                    await handle_set_model(websocket, payload)
                elif msg_type == "get_models":
                    await handle_get_models(websocket)
                elif msg_type == "get_credits":
                    await handle_get_credits(websocket)
                elif msg_type == "clear_history":
                    await handle_clear_history(websocket)
                elif msg_type == "set_config":
                    await handle_set_config(websocket, payload)
                else:
                    print(f"  [??] Unknown: {msg_type}")

            except Exception as handler_error:
                print(f"  [ERR] {msg_type}: {handler_error}")
                import traceback
                traceback.print_exc()
                try:
                    await websocket.send_text(json.dumps({
                        "type": "error",
                        "payload": str(handler_error)
                    }))
                except Exception:
                    pass

    except WebSocketDisconnect:
        if websocket in connected_clients:
            connected_clients.remove(websocket)
        print(f"  [-] Client disconnected. Total: {len(connected_clients)}")
    except Exception as e:
        print(f"  [ERR] WebSocket: {e}")
        if websocket in connected_clients:
            connected_clients.remove(websocket)


# ============================================
# HANDLERS
# ============================================
async def handle_chat(websocket, user_message):
    ai.update_system_prompt()

    await websocket.send_text(json.dumps({
        "type": "typing", "payload": True
    }))

    try:
        result = await ai.chat(user_message)
        response_text = result["response"]
        commands = result["commands"]
        model = result.get("model", "unknown")

        command_results = []
        for cmd in commands:
            cmd_result = await execute_command(cmd)
            command_results.append(cmd_result)

        await websocket.send_text(json.dumps({
            "type": "typing", "payload": False
        }))

        await websocket.send_text(json.dumps({
            "type": "chat_response",
            "payload": {
                "text": response_text,
                "commands_executed": command_results,
                "model": model,
                "timestamp": datetime.now().isoformat()
            }
        }))

        if config.get("auto_speak") and response_text:
            voice.speak(response_text[:500])

    except Exception as e:
        print(f"  [ERR] Chat: {e}")
        import traceback
        traceback.print_exc()

        await websocket.send_text(json.dumps({
            "type": "typing", "payload": False
        }))
        await websocket.send_text(json.dumps({
            "type": "chat_response",
            "payload": {
                "text": f"Error processing request, sir: {str(e)}",
                "commands_executed": [],
                "model": "error",
                "timestamp": datetime.now().isoformat()
            }
        }))


async def handle_voice_listen(websocket):
    await websocket.send_text(json.dumps({
        "type": "voice_status", "payload": "listening"
    }))

    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(None, voice.listen)

    await websocket.send_text(json.dumps({
        "type": "voice_result",
        "payload": {
            "text": result.get("text", ""),
            "success": result["success"],
            "error": result.get("error", "")
        }
    }))

    if result["success"]:
        await handle_chat(websocket, result["text"])


async def handle_voice_speak(text):
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, voice.speak, text)


async def handle_command(websocket, command):
    result = await execute_command(command)
    await websocket.send_text(json.dumps({
        "type": "command_result",
        "payload": result
    }))


async def handle_system_stats(websocket):
    loop = asyncio.get_event_loop()
    stats = await loop.run_in_executor(None, monitor.get_full_stats)
    await websocket.send_text(json.dumps({
        "type": "system_stats",
        "payload": stats
    }))


async def handle_set_api_key(websocket, payload):
    if isinstance(payload, dict):
        key = payload.get("key", "")
    elif isinstance(payload, str):
        key = payload
    else:
        key = str(payload)

    key = key.strip()

    if not key:
        await websocket.send_text(json.dumps({
            "type": "api_key_result",
            "payload": {"success": False, "message": "No key provided", "has_key": False}
        }))
        return

    ai.api_key = key
    os.environ["OPENROUTER_API_KEY"] = key

    try:
        import requests
        r = requests.get(
            "https://openrouter.ai/api/v1/auth/key",
            headers={"Authorization": f"Bearer {key}"},
            timeout=10
        )

        if r.status_code == 200:
            await websocket.send_text(json.dumps({
                "type": "api_key_result",
                "payload": {
                    "success": True,
                    "message": "API key verified, sir!",
                    "has_key": True,
                    "credits": r.json()
                }
            }))
            print(f"  [OK] API Key verified")
        else:
            await websocket.send_text(json.dumps({
                "type": "api_key_result",
                "payload": {
                    "success": True,
                    "message": f"Key saved (HTTP {r.status_code})",
                    "has_key": True
                }
            }))
    except Exception as e:
        await websocket.send_text(json.dumps({
            "type": "api_key_result",
            "payload": {
                "success": True,
                "message": "Key saved (verification skipped)",
                "has_key": True
            }
        }))
        print(f"  [!!] Key saved, verify error: {e}")


async def handle_set_model(websocket, payload):
    if isinstance(payload, dict):
        model_key = payload.get("model", "")
    else:
        model_key = str(payload)

    result = ai.set_model(model_key)
    current = ai.get_current_model()

    await websocket.send_text(json.dumps({
        "type": "model_changed",
        "payload": {"message": result, "model": current}
    }))
    print(f"  [OK] Model: {current.get('name', model_key)}")


async def handle_get_models(websocket):
    await websocket.send_text(json.dumps({
        "type": "models_list",
        "payload": {
            "models": ai.get_models(),
            "current": ai.get_current_model()
        }
    }))


async def handle_get_credits(websocket):
    credits = await ai.get_credits()
    await websocket.send_text(json.dumps({
        "type": "credits_info",
        "payload": credits
    }))


async def handle_clear_history(websocket):
    result = ai.clear_history()
    await websocket.send_text(json.dumps({
        "type": "notification",
        "payload": result
    }))


async def handle_set_config(websocket, payload):
    if isinstance(payload, dict):
        for key, value in payload.items():
            config[key] = value
    await websocket.send_text(json.dumps({
        "type": "config_updated",
        "payload": config
    }))


# ============================================
# COMMAND EXECUTOR
# ============================================
async def execute_command(cmd):
    action = cmd.get("action", "")
    params = cmd.get("params", {})
    loop = asyncio.get_event_loop()

    command_map = {
        "open_app": lambda: pc.open_application(params.get("app", "")),
        "close_app": lambda: pc.close_application(params.get("app", "")),
        "kill_process": lambda: pc.close_application(params.get("name", "")),
        "open_website": lambda: pc.open_website(params.get("url", "")),
        "search_google": lambda: pc.search_google(params.get("query", "")),
        "search_youtube": lambda: pc.search_youtube(params.get("query", "")),
        "play_youtube": lambda: pc.play_youtube(params.get("query", "")),
        "set_volume": lambda: pc.set_volume(params.get("level", 50)),
        "volume_up": lambda: pc.volume_up(params.get("step", 10)),
        "volume_down": lambda: pc.volume_down(params.get("step", 10)),
        "mute": lambda: pc.mute(),
        "set_brightness": lambda: pc.set_brightness(params.get("level", 50)),
        "shutdown": lambda: pc.shutdown(params.get("delay", 0)),
        "restart": lambda: pc.restart(params.get("delay", 0)),
        "sleep": lambda: pc.sleep(),
        "lock": lambda: pc.lock(),
        "cancel_shutdown": lambda: pc.cancel_shutdown(),
        "logoff": lambda: pc.logoff(),
        "screenshot": lambda: pc.take_screenshot(),
        "open_folder": lambda: pc.open_folder(params.get("path", "")),
        "open_file": lambda: pc.open_file(params.get("path", "")),
        "create_file": lambda: pc.create_file(params.get("path", ""), params.get("content", "")),
        "create_folder": lambda: pc.create_folder(params.get("path", "")),
        "delete_file": lambda: pc.delete_file(params.get("path", "")),
        "search_files": lambda: pc.search_files(params.get("filename", "")),
        "run_command": lambda: pc.run_command(params.get("command", "")),
        "dark_mode": lambda: pc.toggle_dark_mode(),
        "empty_recycle_bin": lambda: pc.empty_recycle_bin(),
        "speed_test": lambda: pc.speed_test(),
        "set_wallpaper": lambda: pc.set_wallpaper(params.get("path", "")),
        "copy_clipboard": lambda: pc.copy_to_clipboard(params.get("text", "")),
        "type_text": lambda: pc.type_text(params.get("text", "")),
        "hotkey": lambda: pc.hotkey(*params.get("keys", [])),
    }

    try:
        if action in command_map:
            result = await loop.run_in_executor(None, command_map[action])
            return {
                "success": True,
                "action": action,
                "result": str(result) if not isinstance(result, (dict, list)) else result
            }
        return {"success": False, "action": action, "result": f"Unknown: {action}"}
    except Exception as e:
        print(f"  [ERR] Command {action}: {e}")
        return {"success": False, "action": action, "result": str(e)}


# ============================================
# STATS BROADCAST
# ============================================
async def broadcast_stats():
    while True:
        if connected_clients:
            try:
                loop = asyncio.get_event_loop()
                stats = await loop.run_in_executor(None, monitor.get_full_stats)
                msg = json.dumps({"type": "system_stats", "payload": stats})
                for client in connected_clients[:]:
                    try:
                        await client.send_text(msg)
                    except Exception:
                        if client in connected_clients:
                            connected_clients.remove(client)
            except Exception:
                pass
        await asyncio.sleep(3)


# ============================================
# REST API
# ============================================
@app.get("/api/health")
async def health():
    has_key = bool(ai.api_key) and "PASTE" not in ai.api_key
    return {
        "status": "online",
        "version": "4.2.1",
        "model": ai.get_current_model(),
        "has_api_key": has_key,
        "timestamp": datetime.now().isoformat()
    }


@app.get("/api/models")
async def api_models():
    return ai.get_models()


@app.post("/api/chat")
async def api_chat(body: dict):
    result = await ai.chat(body.get("text", ""))
    cmd_results = []
    for c in result.get("commands", []):
        cmd_results.append(await execute_command(c))
    return {
        "response": result["response"],
        "commands_executed": cmd_results,
        "model": result.get("model")
    }


# ============================================
# MAIN
# ============================================
if __name__ == "__main__":
    print("")
    print("  Starting J.A.R.V.I.S Neural Core...")
    print("")

    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8765,
        reload=True,
        log_level="info"
    )