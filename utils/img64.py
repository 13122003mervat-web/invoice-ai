import base64

def read_image_base64(img_path):
    with open(img_path, "rb") as f:
        return base64.b64encode(f.read()).decode()