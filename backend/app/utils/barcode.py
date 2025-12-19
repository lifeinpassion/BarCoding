"""
Barcode generation utilities.
Supports Code128 and QR Code formats.
"""
import barcode
from barcode.writer import ImageWriter
import qrcode
from io import BytesIO
from PIL import Image
import base64
from typing import Literal


def generate_barcode_code128(
    data: str,
    return_format: Literal["base64", "bytes", "image"] = "base64"
) -> str | bytes | Image.Image:
    """
    Generate Code128 barcode.

    Args:
        data: Data to encode in the barcode
        return_format: Format to return ("base64", "bytes", or "image")

    Returns:
        Barcode in the specified format
    """
    # Create Code128 barcode
    code128 = barcode.get_barcode_class('code128')
    barcode_instance = code128(data, writer=ImageWriter())

    # Generate barcode image to BytesIO
    buffer = BytesIO()
    barcode_instance.write(buffer, options={
        'module_width': 0.2,
        'module_height': 15.0,
        'quiet_zone': 6.5,
        'font_size': 10,
        'text_distance': 5.0,
    })
    buffer.seek(0)

    if return_format == "bytes":
        return buffer.getvalue()
    elif return_format == "image":
        return Image.open(buffer)
    else:  # base64
        img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        return f"data:image/png;base64,{img_base64}"


def generate_qrcode(
    data: str,
    return_format: Literal["base64", "bytes", "image"] = "base64",
    box_size: int = 10,
    border: int = 4
) -> str | bytes | Image.Image:
    """
    Generate QR Code.

    Args:
        data: Data to encode in the QR code
        return_format: Format to return ("base64", "bytes", or "image")
        box_size: Size of each box in pixels
        border: Border size in boxes

    Returns:
        QR code in the specified format
    """
    # Create QR code
    qr = qrcode.QRCode(
        version=1,  # Auto-adjust version based on data
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=box_size,
        border=border,
    )

    qr.add_data(data)
    qr.make(fit=True)

    # Generate image
    img = qr.make_image(fill_color="black", back_color="white")

    # Convert to bytes
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)

    if return_format == "bytes":
        return buffer.getvalue()
    elif return_format == "image":
        return img
    else:  # base64
        img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        return f"data:image/png;base64,{img_base64}"


def generate_item_barcode(sku: str) -> str:
    """
    Generate a standardized barcode for an item based on its SKU.
    Uses Code128 format.

    Args:
        sku: Item SKU

    Returns:
        Barcode string (same as SKU for Code128)
    """
    # For Code128, the barcode data is typically the SKU itself
    # You can customize this to add prefixes, checksums, etc.
    return sku.upper()


def create_printable_label(
    item_name: str,
    sku: str,
    barcode_data: str,
    include_qr: bool = False
) -> bytes:
    """
    Create a printable label with barcode and item information.

    Args:
        item_name: Name of the item
        sku: Item SKU
        barcode_data: Barcode data to encode
        include_qr: Whether to include QR code alongside Code128

    Returns:
        PNG image bytes of the printable label
    """
    from PIL import Image, ImageDraw, ImageFont

    # Generate barcodes
    code128_img = generate_barcode_code128(barcode_data, return_format="image")

    # Create label image
    label_width = 600
    label_height = 300 if not include_qr else 400

    label = Image.new('RGB', (label_width, label_height), color='white')
    draw = ImageDraw.Draw(label)

    # Try to use a font, fall back to default if not available
    try:
        title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
        text_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    except:
        title_font = ImageFont.load_default()
        text_font = ImageFont.load_default()

    # Draw item name
    draw.text((10, 10), item_name[:40], fill='black', font=title_font)

    # Draw SKU
    draw.text((10, 45), f"SKU: {sku}", fill='black', font=text_font)

    # Paste Code128 barcode
    code128_img.thumbnail((550, 150))
    label.paste(code128_img, (25, 80))

    # Add QR code if requested
    if include_qr:
        qr_img = generate_qrcode(barcode_data, return_format="image")
        qr_img.thumbnail((150, 150))
        label.paste(qr_img, (400, 240))

    # Convert to bytes
    buffer = BytesIO()
    label.save(buffer, format='PNG')
    buffer.seek(0)

    return buffer.getvalue()
