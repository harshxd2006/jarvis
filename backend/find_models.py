"""
Find all available FREE models on OpenRouter
"""
import requests

API_KEY = "sk-or-v1-0ef86466fcb"  # Your key prefix - paste FULL key below

# =============================================
# PASTE YOUR FULL API KEY HERE
# =============================================
API_KEY = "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"
# =============================================

print("")
print("  =============================================")
print("    Finding available FREE models...")
print("  =============================================")
print("")

try:
    r = requests.get(
        "https://openrouter.ai/api/v1/models",
        headers={"Authorization": f"Bearer {API_KEY}"},
        timeout=15
    )

    if r.status_code == 200:
        data = r.json()
        models = data.get("data", [])

        free_models = []
        for m in models:
            model_id = m.get("id", "")
            pricing = m.get("pricing", {})
            prompt_price = pricing.get("prompt", "0")
            completion_price = pricing.get("completion", "0")

            # Check if free
            try:
                is_free = float(prompt_price) == 0 and float(completion_price) == 0
            except (ValueError, TypeError):
                is_free = False

            if is_free:
                name = m.get("name", model_id)
                context = m.get("context_length", 0)
                free_models.append({
                    "id": model_id,
                    "name": name,
                    "context": context
                })

        # Sort by context length
        free_models.sort(key=lambda x: x["context"], reverse=True)

        print(f"  Found {len(free_models)} FREE models:\n")
        print(f"  {'MODEL ID':<55} {'NAME':<30} {'CONTEXT':<10}")
        print(f"  {'-'*55} {'-'*30} {'-'*10}")

        for m in free_models[:30]:
            ctx = f"{m['context']//1000}K"
            print(f"  {m['id']:<55} {m['name'][:29]:<30} {ctx:<10}")

        # Test top models
        print(f"\n\n  Testing top free models...\n")

        working_models = []
        test_models = free_models[:15]

        for m in test_models:
            try:
                resp = requests.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {API_KEY}",
                        "Content-Type": "application/json",
                        "HTTP-Referer": "http://localhost:8765",
                        "X-Title": "JARVIS"
                    },
                    json={
                        "model": m["id"],
                        "messages": [{"role": "user", "content": "Say OK"}],
                        "max_tokens": 10
                    },
                    timeout=15
                )

                if resp.status_code == 200:
                    print(f"  [WORKS] {m['id']}")
                    working_models.append(m)
                else:
                    print(f"  [FAIL]  {m['id']} (HTTP {resp.status_code})")

            except Exception as e:
                print(f"  [ERROR] {m['id']} ({e})")

        # Summary
        print(f"\n\n  =============================================")
        print(f"  WORKING FREE MODELS ({len(working_models)}):")
        print(f"  =============================================\n")

        for m in working_models:
            print(f'  "{m["id"]}"')

        if working_models:
            best = working_models[0]
            print(f"\n  RECOMMENDED: {best['id']}")
            print(f"  Copy this model ID into ai_engine.py")
        else:
            print("\n  No working free models found!")
            print("  Try paid models or check your API key")

    else:
        print(f"  Error fetching models: HTTP {r.status_code}")
        print(f"  {r.text[:200]}")

except Exception as e:
    print(f"  Error: {e}")

print("")
input("  Press Enter to exit...")