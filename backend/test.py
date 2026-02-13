"""
JARVIS API Key Tester
Tests if your OpenRouter key works
"""
import requests
import json

print("")
print("  =============================================")
print("    JARVIS - API KEY TESTER")
print("  =============================================")
print("")

# =============================================
# PUT YOUR API KEY HERE
# =============================================
API_KEY = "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"
# =============================================

if "PASTE" in API_KEY or not API_KEY:
    print("  [ERROR] You need to paste your actual API key!")
    print("  Edit this file and replace the API_KEY value")
    print("  Get a key at: https://openrouter.ai/keys")
    input("\n  Press Enter to exit...")
    exit()

print(f"  Key: {API_KEY[:20]}...")
print("")

# Test 1: Check if key is valid
print("  [TEST 1] Checking if key is valid...")
try:
    r = requests.get(
        "https://openrouter.ai/api/v1/auth/key",
        headers={"Authorization": f"Bearer {API_KEY}"},
        timeout=10
    )
    if r.status_code == 200:
        data = r.json()
        label = data.get("data", {}).get("label", "Unknown")
        usage = data.get("data", {}).get("usage", 0)
        limit = data.get("data", {}).get("limit", "No limit")
        print(f"  [PASS] Key is VALID!")
        print(f"         Label: {label}")
        print(f"         Usage: ${usage}")
        print(f"         Limit: {limit}")
    else:
        print(f"  [FAIL] Key check returned: {r.status_code}")
        print(f"         Response: {r.text[:200]}")
        input("\n  Press Enter to exit...")
        exit()
except Exception as e:
    print(f"  [FAIL] Connection error: {e}")
    print("  Make sure you have internet connection!")
    input("\n  Press Enter to exit...")
    exit()

print("")

# Test 2: Send a test message
print("  [TEST 2] Sending test message to AI...")
try:
    r = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:8765",
            "X-Title": "JARVIS Test"
        },
        json={
            "model": "google/gemini-2.0-flash-exp:free",
            "messages": [
                {
                    "role": "system",
                    "content": "You are JARVIS. Reply in one short sentence."
                },
                {
                    "role": "user",
                    "content": "Hello JARVIS, are you online?"
                }
            ],
            "max_tokens": 100
        },
        timeout=30
    )

    if r.status_code == 200:
        data = r.json()
        reply = data["choices"][0]["message"]["content"]
        model = data.get("model", "unknown")
        print(f"  [PASS] AI responded!")
        print(f"         Response: {reply}")
        print(f"         Model: {model}")
    else:
        print(f"  [FAIL] API returned: {r.status_code}")
        error = r.json() if r.text else {}
        msg = error.get("error", {}).get("message", r.text[:200])
        print(f"         Error: {msg}")
        input("\n  Press Enter to exit...")
        exit()

except Exception as e:
    print(f"  [FAIL] Error: {e}")
    input("\n  Press Enter to exit...")
    exit()

print("")
print("  =============================================")
print("    ALL TESTS PASSED! Your key works!")
print("  =============================================")
print("")
print("  Now paste this key into ai_engine.py")
print(f"  self.api_key = \"{API_KEY}\"")
print("")
input("  Press Enter to exit...")