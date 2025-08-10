import os
import json
import time
import numpy as np
from PIL import Image, ImageOps
from PIL.PngImagePlugin import PngInfo

# Import the ComfyUI folder_paths module to get the original SaveImage class
# We don't use it directly but it's good practice to be aware of it.
import folder_paths
from comfy.cli_args import args
    
class SaveImageToAbsolutePath:
    """
    A custom node to save an image to any absolute path on the system.
    This node re-implements the logic from folder_paths.get_save_image_path
    but removes the security check that prevents writing outside the output directory.

    USE WITH CAUTION: This node can overwrite any file on your system that the user
    running ComfyUI has permission to write to. It is intended for trusted, local use only.
    """
    def __init__(self):
        # We don't use the output_dir from folder_paths, but we keep the init structure similar
        self.type = "output"
        self.prefix_append = ""
        self.compress_level = 4

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "images": ("IMAGE",),
                # We add a new input for the full, absolute path
                "absolute_path_prefix": ("STRING", {
                    "multiline": False,
                    "default": "D:\\my_images\\ComfyUI"
                }),
            },
            "hidden": {
                "prompt": "PROMPT", "extra_pnginfo": "EXTRA_PNGINFO"
            },
        }
    RETURN_TYPES = ()
    FUNCTION = "save_images_to_absolute_path"
    OUTPUT_NODE = True
    CATEGORY = "My Custom Nodes" # You can change this category name
    def get_and_create_path(self, filename_prefix):
        """
        This is the custom logic, derived from folder_paths.get_save_image_path.
        The security check has been intentionally removed.
        """
        # --- Start of re-implemented logic from folder_paths.py ---
        def map_filename(filename):
            prefix_len = len(os.path.basename(filename_prefix))
            prefix = filename[:prefix_len + 1]
            try:
                digits = int(filename[prefix_len + 1:].split('_')[0])
            except:
                digits = 0
            return digits, prefix
        # We will use the provided absolute path prefix directly
        full_output_folder = os.path.dirname(filename_prefix)
        filename = os.path.basename(filename_prefix)
        # This is the part that finds the next available number
        try:
            counter = max(filter(lambda a: os.path.normcase(a[1][:-1]) == os.path.normcase(filename) and a[1][-1] == "_", map(map_filename, os.listdir(full_output_folder))))[0] + 1
        except ValueError:
            counter = 1
        except FileNotFoundError:
            # If the directory doesn't exist, create it.
            os.makedirs(full_output_folder, exist_ok=True)
            counter = 1
        # --- End of re-implemented logic ---
        # The subfolder is relative to the path you provided
        subfolder = os.path.relpath(full_output_folder, os.path.dirname(full_output_folder)) if os.path.dirname(full_output_folder) != full_output_folder else ""
        return full_output_folder, filename, counter, subfolder
    def save_images_to_absolute_path(self, images, absolute_path_prefix, prompt=None, extra_pnginfo=None):
        # Call our custom path generation function
        full_output_folder, filename, counter, subfolder = self.get_and_create_path(absolute_path_prefix)
        results = list()
        for (batch_number, image) in enumerate(images):
            i = 255. * image.cpu().numpy()
            img = Image.fromarray(np.clip(i, 0, 255).astype(np.uint8))
            metadata = None
            if not args.disable_metadata:
                metadata = PngInfo()
                if prompt is not None:
                    metadata.add_text("prompt", json.dumps(prompt))
                if extra_pnginfo is not None:
                    for x in extra_pnginfo:
                        metadata.add_text(x, json.dumps(extra_pnginfo[x]))

            filename_with_batch_num = filename.replace("%batch_num%", str(batch_number))
            file = f"{filename_with_batch_num}_{counter:05}_.png"
            img.save(os.path.join(full_output_folder, file), pnginfo=metadata, compress_level=self.compress_level)
            results.append({
                "filename": file,
                "subfolder": subfolder,
                "type": self.type
            })
            counter += 1

        return { "ui": { "images": results } }

# This is the standard way to register the node with ComfyUI
NODE_CLASS_MAPPINGS = {
    "SaveImageToAbsolutePath": SaveImageToAbsolutePath
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "SaveImageToAbsolutePath": "Save Absolute"
}
