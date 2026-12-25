import matplotlib.pyplot as plt

def show_image(image, title="Solar Cell Image"):

    plt.figure(figsize=(5, 5))

    plt.imshow(
        image,
        cmap="gray"
    )

    plt.title(title)

    plt.axis("off")

    plt.show()