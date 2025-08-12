import json
import os

NODE_NAME = "Role selector"

# Get the directory of the current script
current_dir = os.path.dirname(os.path.abspath(__file__))

# Construct the full path to the JSON file
DEFAULT_JSON = os.path.join(current_dir, "custom_prompts.json")

def _load_roles(path):
    """Loads roles from a JSON file."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return list(json.load(f).keys())
    except Exception as e:
        print(f"Error loading roles from {path}: {e}")
        return ["(no roles found)"]

class RoleSelector:
    @classmethod
    def INPUT_TYPES(cls):
        """
        Dynamically loads roles from the JSON file and creates a dropdown menu.
        """
        cls.roles = _load_roles(DEFAULT_JSON)
        
        return {
            "required": {
                "role": (cls.roles, ),
                "manual_prompt": ("STRING", {"default": ""}),
                "prefix": ("STRING", {"default": ""}),
                "suffix": ("STRING", {"default": ""}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("prompt",)
    FUNCTION = "run"
    CATEGORY = "ivan_knows"

    def run(self, role, manual_prompt, prefix, suffix):
        prompt = None

        if manual_prompt and manual_prompt.strip():
            prompt = manual_prompt.strip()
        else:
            try:
                with open(DEFAULT_JSON, "r", encoding="utf-8") as f:
                    roles_data = json.load(f)
                
                prompt_path = roles_data.get(role)
                if prompt_path:
                    full_prompt_path = os.path.join(current_dir, prompt_path)
                    with open(full_prompt_path, "r", encoding="utf-8") as f:
                        prompt = f.read()
                else:
                    prompt = ""

            except Exception as e:
                prompt = f"ERROR reading prompt file: {e}"

        final_prompt = f"{prefix or ''}{prompt or ''}{suffix or ''}"
        return (final_prompt,)

# Node registration
NODE_CLASS_MAPPINGS = {
    "RoleSelector": RoleSelector
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "RoleSelector": "Role Selector"
}

