import json
import os

NODE_NAME = "Role selector"

DEFAULT_JSON = os.path.join(os.path.dirname(__file__), "custom_prompts.json")

def _load_modes(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return {}

    modes = {}
    if isinstance(data, dict):
        for k, v in data.items():
            if isinstance(v, str):
                modes[k] = v
            else:
                modes[k] = json.dumps(v, ensure_ascii=False)
    elif isinstance(data, list):
        for item in data:
            if isinstance(item, dict) and "name" in item and "prompt" in item:
                modes[item["name"]] = item["prompt"]
            elif isinstance(item, str):
                modes[item] = item
    return modes

SEEDED_MODES = _load_modes(DEFAULT_JSON)
SEED_CHOICES = list(SEEDED_MODES.keys()) or ["(no modes found)"]

class RoleSelector:
    @staticmethod
    def INPUT_TYPES():
        return {
            "required": {
                "json_path": ("STRING", {"default": DEFAULT_JSON}),
                "mode": ("STRING", {"default": SEED_CHOICES[0], "choices": SEED_CHOICES}),
                "manual_prompt": ("STRING", {"default": ""}),
                "prefix": ("STRING", {"default": ""}),
                "suffix": ("STRING", {"default": ""}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("prompt",)
    FUNCTION = "run"
    CATEGORY = "ivan_knows"

    def run(self, json_path, mode, manual_prompt, prefix, suffix):
        prompt = None

        if manual_prompt and manual_prompt.strip():
            prompt = manual_prompt.strip()
        else:
            try:
                if os.path.exists(json_path):
                    modes = _load_modes(json_path)
                else:
                    modes = _load_modes(DEFAULT_JSON)
                if mode in modes:
                    prompt = modes[mode]
                elif modes:
                    first = next(iter(modes.keys()))
                    prompt = modes[first]
                else:
                    prompt = ""
            except Exception as e:
                prompt = f"ERROR reading JSON: {e}"

        final = f"{prefix or ''}{prompt or ''}{suffix or ''}"
        return (final,)
    

# This is the standard way to register the node with ComfyUI
NODE_CLASS_MAPPINGS = {
    "RoleSelector": RoleSelector
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "RoleSelector": "Role Selector"
}

