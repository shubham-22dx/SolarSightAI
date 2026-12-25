import cv2

def load_image(image_path):

    image = cv2.imread(
        image_path,
        cv2.IMREAD_GRAYSCALE
    )

    if image is None:
        raise ValueError("Image could not be loaded!")

    resized_image = cv2.resize(
        image,
        (224, 224)
    )

    normalized_image = resized_image / 255.0

    return normalized_image