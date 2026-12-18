"""Only verified raster images from private uploads or existing site assets."""
import hashlib
import io
from pathlib import Path, PurePosixPath
from PIL import Image, UnidentifiedImageError
from django.conf import settings
from django.core.exceptions import ValidationError

MAX_IMAGE_BYTES = 12 * 1024 * 1024
FORMATS = {'JPEG': ('jpg','image/jpeg'), 'PNG': ('png','image/png'), 'WEBP': ('webp','image/webp')}

def local_asset_path(value):
    path = PurePosixPath(value)
    if not value or '\\' in value or '%' in value or path.is_absolute() or '..' in path.parts or not path.parts or path.parts[0] != 'assets':
        raise ValidationError('Use an existing assets/... raster image path.')
    root = (Path(settings.STUDIO_SITE_ROOT) / 'assets').resolve()
    resolved = (Path(settings.STUDIO_SITE_ROOT) / path).resolve()
    if not resolved.is_relative_to(root) or not resolved.is_file():
        raise ValidationError('Existing image not found under assets/.')
    return resolved

def asset_bytes(asset):
    try:
        if asset.upload:
            if not asset.upload._committed:
                asset.upload.seek(0)
                data = asset.upload.read(MAX_IMAGE_BYTES+1)
                asset.upload.seek(0)
            else:
                asset.upload.open('rb')
                try: data = asset.upload.read(MAX_IMAGE_BYTES+1)
                finally: asset.upload.close()
        elif asset.local_path:
            with local_asset_path(asset.local_path).open('rb') as f:
                data = f.read(MAX_IMAGE_BYTES+1)
        else:
            raise ValidationError('Remote image references must be downloaded and uploaded manually.')
        if not data or len(data) > MAX_IMAGE_BYTES:
            raise ValidationError('Image must be 12 MB or smaller.')
        with Image.open(io.BytesIO(data)) as image:
            fmt = image.format
            if fmt not in FORMATS or image.width * image.height > 24_000_000 or getattr(image,'is_animated',False):
                raise ValidationError('Choose a static JPG, PNG or WebP up to 24 megapixels.')
            image.verify()
        ext, mime = FORMATS[fmt]
        return data, ext, mime, hashlib.sha256(data).hexdigest()
    except (OSError, ValueError, UnidentifiedImageError, Image.DecompressionBombError) as exc:
        raise ValidationError('Invalid or unavailable raster image.') from exc

def check_asset(asset):
    asset_bytes(asset)
