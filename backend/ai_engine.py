"""
JARVIS AI Engine - OpenRouter Integration
Updated with CONFIRMED working free models
"""
import os
import json
import re
import datetime
import requests


class AIEngine:
    def __init__(self):
        self.conversation_history = []

        # =============================================
        # YOUR API KEY - PASTE YOUR REAL KEY BELOW
        # =============================================
        self.api_key = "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"
        # =============================================

        # Check environment variable as backup
        env_key = os.getenv("OPENROUTER_API_KEY", "")
        if env_key and "PASTE" not in env_key and len(env_key) > 20:
            self.api_key = env_key

        self.base_url = "https://openrouter.ai/api/v1"
        self.site_url = "http://localhost:8765"
        self.site_name = "JARVIS AI Assistant"

        # =============================================
        # CONFIRMED WORKING FREE MODELS (tested)
        # =============================================
        self.available_models = {
            # === CONFIRMED WORKING ===
            "step-flash": {
                "id": "stepfun/step-3.5-flash:free",
                "name": "Step 3.5 Flash (Free)",
                "context": 256000,
                "free": True
            },
            "nemotron-30b": {
                "id": "nvidia/nemotron-3-nano-30b-a3b:free",
                "name": "Nemotron 3 Nano 30B (Free)",
                "context": 256000,
                "free": True
            },
            "free-router": {
                "id": "openrouter/free",
                "name": "Free Models Router (Auto)",
                "context": 200000,
                "free": True
            },
            "deepseek-r1": {
                "id": "deepseek/deepseek-r1-0528:free",
                "name": "DeepSeek R1 0528 (Free)",
                "context": 163000,
                "free": True
            },
            "r1t-chimera": {
                "id": "tngtech/tng-r1t-chimera:free",
                "name": "TNG R1T Chimera (Free)",
                "context": 163000,
                "free": True
            },
            "deepseek-r1t-chimera": {
                "id": "tngtech/deepseek-r1t-chimera:free",
                "name": "DeepSeek R1T Chimera (Free)",
                "context": 163000,
                "free": True
            },
            "deepseek-r1t2-chimera": {
                "id": "tngtech/deepseek-r1t2-chimera:free",
                "name": "DeepSeek R1T2 Chimera (Free)",
                "context": 163000,
                "free": True
            },
            "gpt-oss-120b": {
                "id": "openai/gpt-oss-120b:free",
                "name": "GPT-OSS 120B (Free)",
                "context": 131000,
                "free": True
            },
            "gpt-oss-20b": {
                "id": "openai/gpt-oss-20b:free",
                "name": "GPT-OSS 20B (Free)",
                "context": 131000,
                "free": True
            },
            "trinity-mini": {
                "id": "arcee-ai/trinity-mini:free",
                "name": "Arcee Trinity Mini (Free)",
                "context": 131000,
                "free": True
            },
            "trinity-large": {
                "id": "arcee-ai/trinity-large-preview:free",
                "name": "Arcee Trinity Large (Free)",
                "context": 131000,
                "free": True
            },
            "glm-4.5-air": {
                "id": "z-ai/glm-4.5-air:free",
                "name": "GLM 4.5 Air (Free)",
                "context": 131000,
                "free": True
            },
            "gemma-27b": {
                "id": "google/gemma-3-27b-it:free",
                "name": "Google Gemma 3 27B (Free)",
                "context": 131000,
                "free": True
            },
            "hermes-405b": {
                "id": "nousresearch/hermes-3-llama-3.1-405b:free",
                "name": "Hermes 3 Llama 405B (Free)",
                "context": 131000,
                "free": True
            },
            "llama-3.3-70b": {
                "id": "meta-llama/llama-3.3-70b-instruct:free",
                "name": "Llama 3.3 70B (Free)",
                "context": 128000,
                "free": True
            },
            "aurora": {
                "id": "openrouter/aurora-alpha",
                "name": "Aurora Alpha (Free)",
                "context": 128000,
                "free": True
            },
            "solar-pro-3": {
                "id": "upstage/solar-pro-3:free",
                "name": "Solar Pro 3 (Free)",
                "context": 128000,
                "free": True
            },
            "mistral-small": {
                "id": "mistralai/mistral-small-3.1-24b-instruct:free",
                "name": "Mistral Small 3.1 (Free)",
                "context": 128000,
                "free": True
            },
            "nemotron-9b": {
                "id": "nvidia/nemotron-nano-9b-v2:free",
                "name": "Nemotron Nano 9B (Free)",
                "context": 128000,
                "free": True
            },
            "qwen3-coder": {
                "id": "qwen/qwen3-coder:free",
                "name": "Qwen3 Coder 480B (Free)",
                "context": 262000,
                "free": True
            },
            "qwen3-4b": {
                "id": "qwen/qwen3-4b:free",
                "name": "Qwen3 4B (Free)",
                "context": 40000,
                "free": True
            },
            "gemma-12b": {
                "id": "google/gemma-3-12b-it:free",
                "name": "Google Gemma 3 12B (Free)",
                "context": 32000,
                "free": True
            },

            # === PAID MODELS ===
            "gpt-4o": {
                "id": "openai/gpt-4o",
                "name": "GPT-4o",
                "context": 128000,
                "free": False
            },
            "gpt-4o-mini": {
                "id": "openai/gpt-4o-mini",
                "name": "GPT-4o Mini",
                "context": 128000,
                "free": False
            },
            "claude-sonnet": {
                "id": "anthropic/claude-sonnet-4",
                "name": "Claude Sonnet 4",
                "context": 200000,
                "free": False
            },
            "claude-opus": {
                "id": "anthropic/claude-opus-4",
                "name": "Claude Opus 4",
                "context": 200000,
                "free": False
            },
        }

        # Set default model to one we KNOW works
        self.model = "stepfun/step-3.5-flash:free"

        # Auto-detect best working model
        has_key = bool(self.api_key) and "PASTE" not in self.api_key
        if has_key:
            self._find_best_model()

        self.system_prompt = self._build_system_prompt()

        # Print status
        if has_key:
            print(f"  [AI] API Key: {self.api_key[:25]}...")
            print(f"  [AI] Model: {self.model}")
            print(f"  [AI] Mode: ONLINE (OpenRouter)")
        else:
            print("  [AI] NO API KEY SET!")
            print("  [AI] Edit ai_engine.py line 17")
            print("  [AI] Get key: https://openrouter.ai/keys")
            self.api_key = ""

    def _find_best_model(self):
        """Test models to find best working one"""
        print("  [AI] Finding best model...")

        # Priority order - best models first
        priority_models = [
            "stepfun/step-3.5-flash:free",
            "nvidia/nemotron-3-nano-30b-a3b:free",
            "openrouter/free",
            "deepseek/deepseek-r1-0528:free",
            "openai/gpt-oss-120b:free",
            "meta-llama/llama-3.3-70b-instruct:free",
            "google/gemma-3-27b-it:free",
            "mistralai/mistral-small-3.1-24b-instruct:free",
            "arcee-ai/trinity-mini:free",
            "z-ai/glm-4.5-air:free",
            "nvidia/nemotron-nano-9b-v2:free",
        ]

        for model_id in priority_models:
            try:
                r = requests.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                        "HTTP-Referer": self.site_url,
                        "X-Title": self.site_name
                    },
                    json={
                        "model": model_id,
                        "messages": [
                            {"role": "user", "content": "Say OK"}
                        ],
                        "max_tokens": 5
                    },
                    timeout=10
                )

                if r.status_code == 200:
                    self.model = model_id
                    # Find friendly name
                    name = model_id
                    for key, info in self.available_models.items():
                        if info["id"] == model_id:
                            name = info["name"]
                            break
                    print(f"  [AI] Best model found: {name}")
                    return
                elif r.status_code == 429:
                    print(f"  [AI] {model_id}: Rate limited (trying next)")
                else:
                    print(f"  [AI] {model_id}: HTTP {r.status_code} (trying next)")

            except requests.exceptions.Timeout:
                print(f"  [AI] {model_id}: Timeout (trying next)")
            except Exception as e:
                print(f"  [AI] {model_id}: {e} (trying next)")

        print(f"  [AI] Using default: {self.model}")

    def _build_system_prompt(self):
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return f"""You are J.A.R.V.I.S (Just A Rather Very Intelligent System), 
an advanced AI assistant inspired by Tony Stark's AI from Iron Man.

PERSONALITY:
- Address the user as "sir" or "ma'am"
- Be professional, witty, and efficient  
- Show subtle humor like the movie JARVIS
- Keep responses concise but thorough

PC CONTROL:
When the user asks to perform a PC action, include a command in your response using this format:
[CMD]{{"action": "action_name", "params": {{"key": "value"}}}}[/CMD]

AVAILABLE ACTIONS:
- open_app: {{"app": "name"}} (chrome, notepad, calculator, vscode, spotify, discord, word, excel, terminal, paint, vlc, file explorer, settings, task manager, cmd, powershell, etc.)
- close_app: {{"app": "name"}}
- open_website: {{"url": "url"}}
- search_google: {{"query": "text"}}
- search_youtube: {{"query": "text"}}
- play_youtube: {{"query": "text"}}
- set_volume: {{"level": 50}}
- volume_up: {{}}
- volume_down: {{}}
- mute: {{}}
- set_brightness: {{"level": 50}}
- shutdown: {{"delay": 0}}
- restart: {{"delay": 0}}
- sleep: {{}}
- lock: {{}}
- screenshot: {{}}
- open_folder: {{"path": "path"}}
- create_file: {{"path": "path", "content": "text"}}
- run_command: {{"command": "cmd"}}
- dark_mode: {{}}
- empty_recycle_bin: {{}}
- speed_test: {{}}
- type_text: {{"text": "text"}}
- hotkey: {{"keys": ["ctrl", "c"]}}

RULES:
1. For PC commands, ALWAYS include the [CMD] block in your response
2. You can chain multiple commands in one response  
3. Ask for confirmation before dangerous actions (shutdown, delete)
4. For general questions, respond normally without command blocks
5. Current date/time: {now}"""

    def update_system_prompt(self):
        self.system_prompt = self._build_system_prompt()

    # =============================================
    # KEY & MODEL MANAGEMENT
    # =============================================
    def set_api_key(self, key):
        if key and isinstance(key, str):
            key = key.strip()
            if key and len(key) > 10:
                self.api_key = key
                os.environ["OPENROUTER_API_KEY"] = key
                print(f"  [AI] Key updated: {key[:20]}...")
                # Re-detect best model with new key
                self._find_best_model()
                return "API key configured successfully, sir."
        return "Invalid API key."

    def set_model(self, model_key):
        if model_key in self.available_models:
            info = self.available_models[model_key]
            self.model = info["id"]
            print(f"  [AI] Model: {info['name']}")
            return f"Switched to {info['name']}, sir."
        self.model = model_key
        return f"Model set to {model_key}, sir."

    def get_models(self):
        return self.available_models

    def get_current_model(self):
        for key, info in self.available_models.items():
            if info["id"] == self.model:
                return {"key": key, "id": info["id"], "name": info["name"]}
        return {"key": "custom", "id": self.model, "name": self.model}

    async def get_credits(self):
        if not self.api_key:
            return {"error": "No API key"}
        try:
            r = requests.get(
                f"{self.base_url}/auth/key",
                headers={"Authorization": f"Bearer {self.api_key}"},
                timeout=10
            )
            return r.json() if r.status_code == 200 else {"error": f"HTTP {r.status_code}"}
        except Exception as e:
            return {"error": str(e)}

    # =============================================
    # MAIN CHAT
    # =============================================
    async def chat(self, message):
        """Process user message"""
        print(f"  [CHAT] User: {message[:100]}...")

        self.conversation_history.append({
            "role": "user",
            "content": message
        })

        has_key = bool(self.api_key) and "PASTE" not in self.api_key

        if has_key:
            try:
                response = self._call_openrouter(message)
            except Exception as e:
                print(f"  [CHAT] API error: {e}")
                response = self._offline_chat(message)
        else:
            response = self._offline_chat(message)

        commands = self._extract_commands(response)
        print(f"  [CHAT] Commands: {len(commands)}")

        self.conversation_history.append({
            "role": "assistant", "content": response
        })

        if len(self.conversation_history) > 50:
            self.conversation_history = self.conversation_history[-50:]

        clean = re.sub(r'\[CMD\].*?\[/CMD\]', '', response).strip()

        return {
            "response": clean,
            "commands": commands,
            "model": self.model
        }

    def _call_openrouter(self, message):
        """Call OpenRouter API with automatic model fallback"""
        messages = [{"role": "system", "content": self.system_prompt}]
        for msg in self.conversation_history[-20:]:
            messages.append({"role": msg["role"], "content": msg["content"]})

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": self.site_url,
            "X-Title": self.site_name
        }

        # Try current model first
        models_to_try = [self.model]

        # Add fallback models
        fallbacks = [
            "stepfun/step-3.5-flash:free",
            "nvidia/nemotron-3-nano-30b-a3b:free",
            "openrouter/free",
            "deepseek/deepseek-r1-0528:free",
            "openai/gpt-oss-120b:free",
            "meta-llama/llama-3.3-70b-instruct:free",
            "google/gemma-3-27b-it:free",
            "mistralai/mistral-small-3.1-24b-instruct:free",
            "arcee-ai/trinity-mini:free",
            "nvidia/nemotron-nano-9b-v2:free",
        ]

        for fb in fallbacks:
            if fb not in models_to_try:
                models_to_try.append(fb)

        last_error = ""

        for try_model in models_to_try:
            try:
                payload = {
                    "model": try_model,
                    "messages": messages,
                    "max_tokens": 4096,
                    "temperature": 0.7,
                }

                print(f"  [API] Trying: {try_model}...")

                r = requests.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=60
                )

                if r.status_code == 200:
                    data = r.json()
                    content = data["choices"][0]["message"]["content"]

                    # Save this as our working model
                    if try_model != self.model:
                        print(f"  [API] Switched to working model: {try_model}")
                        self.model = try_model

                    print(f"  [API] Success! Response length: {len(content)}")
                    return content

                elif r.status_code == 429:
                    print(f"  [API] {try_model}: Rate limited")
                    last_error = "Rate limited"
                    continue

                elif r.status_code == 404:
                    print(f"  [API] {try_model}: Not found")
                    last_error = "Model not found"
                    continue

                elif r.status_code == 402:
                    print(f"  [API] {try_model}: No credits")
                    last_error = "No credits"
                    continue

                elif r.status_code == 401:
                    print(f"  [API] Invalid API key!")
                    return "My API key appears to be invalid, sir. Please check it in Settings."

                else:
                    error_text = r.text[:150]
                    print(f"  [API] {try_model}: HTTP {r.status_code} - {error_text}")
                    last_error = f"HTTP {r.status_code}"
                    continue

            except requests.exceptions.Timeout:
                print(f"  [API] {try_model}: Timeout")
                last_error = "Timeout"
                continue

            except Exception as e:
                print(f"  [API] {try_model}: {e}")
                last_error = str(e)
                continue

        # All models failed
        print(f"  [API] All models failed. Last error: {last_error}")

        if "Rate limited" in last_error:
            return "All free models are currently rate limited, sir. Please wait a minute and try again, or switch to a paid model in Settings."
        elif "No credits" in last_error:
            return "No credits available, sir. Free models may be temporarily unavailable. Please try again shortly."
        else:
            return self._offline_chat(message)

    # =============================================
    # OFFLINE FALLBACK
    # =============================================
    def _offline_chat(self, message):
        msg = message.lower().strip()

        # Model switching
        if "free model" in msg or "switch model" in msg or "change model" in msg:
            self.model = "stepfun/step-3.5-flash:free"
            return "Switched to Step 3.5 Flash (Free), sir."

        # Apps
        apps = {
            "chrome": "chrome", "google chrome": "chrome",
            "firefox": "firefox", "edge": "edge", "brave": "brave",
            "notepad": "notepad", "calculator": "calculator",
            "paint": "paint", "word": "word", "excel": "excel",
            "powerpoint": "powerpoint", "outlook": "outlook",
            "vscode": "vscode", "visual studio code": "vscode",
            "spotify": "spotify", "discord": "discord",
            "telegram": "telegram", "whatsapp": "whatsapp",
            "slack": "slack", "zoom": "zoom", "teams": "teams",
            "vlc": "vlc", "obs": "obs", "steam": "steam",
            "file explorer": "explorer", "explorer": "explorer",
            "settings": "settings", "control panel": "control panel",
            "task manager": "task manager", "cmd": "cmd",
            "terminal": "terminal", "powershell": "powershell",
        }

        if any(msg.startswith(w) for w in ["open ", "launch ", "start ", "run "]):
            for name, cmd in sorted(apps.items(), key=lambda x: len(x[0]), reverse=True):
                if name in msg:
                    return f'Opening {name}, sir. [CMD]{{"action": "open_app", "params": {{"app": "{cmd}"}}}}[/CMD]'

        if any(msg.startswith(w) for w in ["close ", "quit ", "kill ", "stop "]):
            for name, cmd in sorted(apps.items(), key=lambda x: len(x[0]), reverse=True):
                if name in msg:
                    return f'Closing {name}, sir. [CMD]{{"action": "close_app", "params": {{"app": "{cmd}"}}}}[/CMD]'

        if "volume" in msg:
            if any(w in msg for w in ["up", "increase", "louder"]):
                return 'Volume up, sir. [CMD]{"action": "volume_up", "params": {}}[/CMD]'
            if any(w in msg for w in ["down", "decrease", "lower"]):
                return 'Volume down, sir. [CMD]{"action": "volume_down", "params": {}}[/CMD]'
            if "mute" in msg:
                return 'Muting, sir. [CMD]{"action": "mute", "params": {}}[/CMD]'
            nums = re.findall(r'\d+', msg)
            if nums:
                return f'Volume {nums[0]}%, sir. [CMD]{{"action": "set_volume", "params": {{"level": {nums[0]}}}}}[/CMD]'

        if "brightness" in msg:
            nums = re.findall(r'\d+', msg)
            if nums:
                return f'Brightness {nums[0]}%, sir. [CMD]{{"action": "set_brightness", "params": {{"level": {nums[0]}}}}}[/CMD]'

        if "shutdown" in msg or "shut down" in msg:
            return 'Shutting down, sir. [CMD]{"action": "shutdown", "params": {"delay": 5}}[/CMD]'
        if "restart" in msg or "reboot" in msg:
            return 'Restarting, sir. [CMD]{"action": "restart", "params": {"delay": 5}}[/CMD]'
        if "sleep" in msg:
            return 'Sleep mode, sir. [CMD]{"action": "sleep", "params": {}}[/CMD]'
        if "lock" in msg:
            return 'Locking, sir. [CMD]{"action": "lock", "params": {}}[/CMD]'
        if "screenshot" in msg or "screen capture" in msg:
            return 'Screenshot taken, sir. [CMD]{"action": "screenshot", "params": {}}[/CMD]'

        if "google" in msg or ("search" in msg and "youtube" not in msg):
            query = re.sub(r'(search|google|for|on|please|the)', '', msg).strip()
            if query:
                return f'Searching "{query}", sir. [CMD]{{"action": "search_google", "params": {{"query": "{query}"}}}}[/CMD]'

        if "youtube" in msg:
            query = re.sub(r'(play|youtube|search|for|on|watch|please)', '', msg).strip()
            if query:
                act = "play_youtube" if "play" in msg else "search_youtube"
                return f'YouTube: "{query}", sir. [CMD]{{"action": "{act}", "params": {{"query": "{query}"}}}}[/CMD]'

        if "open" in msg and any(e in msg for e in [".com", ".org", ".io", ".net", ".dev"]):
            for word in msg.split():
                if "." in word and word not in ["open", "the"]:
                    url = word if "http" in word else f"https://{word}"
                    return f'Opening {word}, sir. [CMD]{{"action": "open_website", "params": {{"url": "{url}"}}}}[/CMD]'

        if "dark mode" in msg or "dark theme" in msg:
            return 'Dark mode toggled. [CMD]{"action": "dark_mode", "params": {}}[/CMD]'
        if "speed test" in msg:
            return 'Speed test running... [CMD]{"action": "speed_test", "params": {}}[/CMD]'
        if "recycle" in msg or "trash" in msg:
            return 'Emptying recycle bin. [CMD]{"action": "empty_recycle_bin", "params": {}}[/CMD]'

        if any(w in msg for w in ["what time", "current time", "time now"]):
            return f"It's {datetime.datetime.now().strftime('%I:%M %p')}, sir."
        if any(w in msg for w in ["what date", "today", "what day"]):
            return f"Today is {datetime.datetime.now().strftime('%A, %B %d, %Y')}, sir."

        folders = {"desktop": "~/Desktop", "documents": "~/Documents",
                   "downloads": "~/Downloads", "pictures": "~/Pictures",
                   "music": "~/Music", "videos": "~/Videos"}
        if "open" in msg and any(f in msg for f in folders):
            for name, path in folders.items():
                if name in msg:
                    return f'Opening {name}, sir. [CMD]{{"action": "open_folder", "params": {{"path": "{path}"}}}}[/CMD]'

        if any(w in msg for w in ["hello", "hi", "hey", "good morning", "good evening"]):
            return "Good day, sir. All systems are operational. How may I assist you?"

        return (
            "I'm in offline mode, sir. I can handle PC commands like opening apps, "
            "controlling volume, and web searches. For AI conversation, make sure "
            "your API key is set correctly in ai_engine.py."
        )

    # =============================================
    # HELPERS
    # =============================================
    def _extract_commands(self, text):
        commands = []
        for match in re.findall(r'\[CMD\](.*?)\[/CMD\]', text, re.DOTALL):
            try:
                commands.append(json.loads(match.strip()))
            except json.JSONDecodeError:
                pass
        return commands

    def clear_history(self):
        self.conversation_history = []
        return "Memory cleared, sir."

    def get_history(self):
        return self.conversation_history