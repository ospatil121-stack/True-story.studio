# Languages: label -> (language name for Claude, default voice, alternate voice)
LANGUAGES = {
    "English": ("English", "en-US-AriaNeural", "en-US-GuyNeural"),
    "Hindi": ("Hindi", "hi-IN-SwaraNeural", "hi-IN-MadhurNeural"),
    "Marathi": ("Marathi", "mr-IN-AarohiNeural", "mr-IN-ManoharNeural"),
    "Tamil": ("Tamil", "ta-IN-PallaviNeural", "ta-IN-ValluvarNeural"),
    "Telugu": ("Telugu", "te-IN-ShrutiNeural", "te-IN-MohanNeural"),
    "Bengali": ("Bengali", "bn-IN-TanishaaNeural", "bn-IN-BashkarNeural"),
    "Gujarati": ("Gujarati", "gu-IN-DhwaniNeural", "gu-IN-NiranjanNeural"),
    "Spanish": ("Spanish", "es-ES-ElviraNeural", "es-ES-AlvaroNeural"),
    "French": ("French", "fr-FR-DeniseNeural", "fr-FR-HenriNeural"),
}

# Styles: label -> style words added to every image prompt
STYLES = {
    "Cinematic realistic": "cinematic film still, dramatic lighting, shallow depth of field, 35mm",
    "Documentary": "documentary photograph, natural light, candid, muted colors",
    "Animated 3D": "3D animated movie style, soft lighting, vibrant colors",
    "Anime": "anime style, detailed background, expressive characters",
    "Watercolor storybook": "watercolor illustration, storybook, soft textures",
    "Vintage archive": "vintage archival photograph, sepia tone, film grain",
}

VIDEO_SIZES = {
    "Landscape 16:9": (1280, 720),
    "Vertical 9:16": (720, 1280),
    "Square 1:1": (1024, 1024),
}

STORY_TYPES = ["My personal story", "True event / history", "Fictional story"]
