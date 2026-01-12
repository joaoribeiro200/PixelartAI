from PIL import Image
import numpy as np
from app.providers.base import AIProvider
from app.config import settings


class LocalProvider(AIProvider):
    DITHER_KERNELS = {
        "nearest": None,
        "floydsteinberg": [
            (1, 0, 7/16),
            (-1, 1, 3/16),
            (0, 1, 5/16),
            (1, 1, 1/16),
        ],
        "falsefloydsteinberg": [
            (1, 0, 3/8),
            (0, 1, 3/8),
            (1, 1, 2/8),
        ],
        "stucki": [
            (1, 0, 8/42),
            (2, 0, 4/42),
            (-2, 1, 2/42),
            (-1, 1, 4/42),
            (0, 1, 8/42),
            (1, 1, 4/42),
            (2, 1, 2/42),
            (-2, 2, 1/42),
            (-1, 2, 2/42),
            (0, 2, 4/42),
            (1, 2, 2/42),
            (2, 2, 1/42),
        ],
        "atkinson": [
            (1, 0, 1/8),
            (2, 0, 1/8),
            (-1, 1, 1/8),
            (0, 1, 1/8),
            (1, 1, 1/8),
            (0, 2, 1/8),
        ],
        "jarvis": [
            (1, 0, 7/48),
            (2, 0, 5/48),
            (-2, 1, 3/48),
            (-1, 1, 5/48),
            (0, 1, 7/48),
            (1, 1, 5/48),
            (2, 1, 3/48),
            (-2, 2, 1/48),
            (-1, 2, 3/48),
            (0, 2, 5/48),
            (1, 2, 3/48),
            (2, 2, 1/48),
        ],
        "burkes": [
            (1, 0, 8/32),
            (2, 0, 4/32),
            (-2, 1, 2/32),
            (-1, 1, 4/32),
            (0, 1, 8/32),
            (1, 1, 4/32),
            (2, 1, 2/32),
        ],
        "sierra": [
            (1, 0, 5/32),
            (2, 0, 3/32),
            (-2, 1, 2/32),
            (-1, 1, 4/32),
            (0, 1, 5/32),
            (1, 1, 4/32),
            (2, 1, 2/32),
            (-1, 2, 2/32),
            (0, 2, 3/32),
            (1, 2, 2/32),
        ],
        "twosierra": [
            (1, 0, 4/16),
            (2, 0, 3/16),
            (-2, 1, 1/16),
            (-1, 1, 2/16),
            (0, 1, 3/16),
            (1, 1, 2/16),
            (2, 1, 1/16),
        ],
        "sierralite": [
            (1, 0, 2/4),
            (-1, 1, 1/4),
            (0, 1, 1/4),
        ],
    }
    
    def __init__(self, api_key: str = ""):
        super().__init__(api_key or "local")
    
    @property
    def name(self) -> str:
        return "Local (No AI)"
    
    @property
    def supported_models(self) -> list[str]:
        return ["algorithmic"]
    
    def _get_palette_colors(self, palette_name: str) -> list[tuple[int, int, int]] | None:
        palettes = settings.palettes
        if palette_name not in palettes:
            return None
        
        colors = []
        for hex_color in palettes[palette_name]["colors"]:
            hex_code = hex_color.lstrip('#')
            r = int(hex_code[0:2], 16)
            g = int(hex_code[2:4], 16)
            b = int(hex_code[4:6], 16)
            colors.append((r, g, b))
        return colors
    
    async def generate_pixel_art(
        self,
        image: Image.Image,
        prompt: str,
        palette: str | None = None,
        **kwargs
    ) -> Image.Image:
        dither_name = (kwargs.get("dither", "nearest") or "nearest").lower()
        pixel_size = kwargs.get("pixel_size", 8) or 8
        
        if image.mode in ('RGBA', 'P'):
            image = image.convert('RGB')
        
        width, height = image.size
        new_width = max(1, width // pixel_size)
        new_height = max(1, height // pixel_size)
        
        small = image.resize((new_width, new_height), Image.Resampling.BILINEAR)
        
        colors = None
        if palette:
            colors = self._get_palette_colors(palette)
        
        if colors is None:
            colors = self._generate_adaptive_palette(small, 16)
        
        if dither_name == "nearest" or dither_name not in self.DITHER_KERNELS:
            small = self._apply_nearest_color(small, colors)
        else:
            kernel = self.DITHER_KERNELS[dither_name]
            small = self._apply_error_diffusion(small, colors, kernel)
        
        return small.resize((width, height), Image.Resampling.NEAREST)
    
    def _apply_nearest_color(self, image: Image.Image, colors: list[tuple[int, int, int]]) -> Image.Image:
        img_array = np.array(image, dtype=np.float32)
        colors_array = np.array(colors, dtype=np.float32)
        
        pixels = img_array.reshape(-1, 3)
        distances = np.linalg.norm(pixels[:, np.newaxis] - colors_array, axis=2)
        nearest_indices = np.argmin(distances, axis=1)
        result = colors_array[nearest_indices].reshape(img_array.shape).astype(np.uint8)
        
        return Image.fromarray(result, 'RGB')
    
    def _apply_error_diffusion(
        self,
        image: Image.Image,
        colors: list[tuple[int, int, int]],
        kernel: list[tuple[int, int, float]]
    ) -> Image.Image:
        img_array = np.array(image, dtype=np.float64)
        colors_array = np.array(colors, dtype=np.float64)
        height, width = img_array.shape[:2]
        
        for y in range(height):
            for x in range(width):
                old_pixel = img_array[y, x].copy()
                
                distances = np.sum((colors_array - old_pixel) ** 2, axis=1)
                nearest_idx = np.argmin(distances)
                new_pixel = colors_array[nearest_idx]
                
                img_array[y, x] = new_pixel
                error = old_pixel - new_pixel
                
                for dx, dy, weight in kernel:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < width and 0 <= ny < height:
                        img_array[ny, nx] += error * weight
        
        img_array = np.clip(img_array, 0, 255).astype(np.uint8)
        return Image.fromarray(img_array, 'RGB')
    
    def _generate_adaptive_palette(self, image: Image.Image, num_colors: int) -> list[tuple[int, int, int]]:
        quantized = image.quantize(colors=num_colors, method=Image.Quantize.MEDIANCUT)
        palette = quantized.getpalette()[:num_colors * 3]
        
        colors = []
        for i in range(0, len(palette), 3):
            colors.append((palette[i], palette[i + 1], palette[i + 2]))
        
        return colors
    
    async def validate_api_key(self) -> bool:
        return True
