import streamlit as st
from PIL import Image, UnidentifiedImageError
from io import BytesIO

import potato
from segmentation import overlay

st.set_page_config(page_title="Potato Doctor", page_icon="🥔", layout="centered")

st.title("🥔 Potato Doctor")
st.write("Check a potato leaf using an existing image or take a photo with your camera.")

source = st.radio(
    "Choose how to provide the leaf image",
    ("Upload an image", "Take a photo"),
    horizontal=True,
)

image_file = None
if source == "Upload an image":
    image_file = st.file_uploader(
        "Upload a photo of one potato leaf",
        type=["jpg", "jpeg", "png"],
        help="Choose a clear photo showing one leaf.",
    )
else:
    image_file = st.camera_input(
        "Take a photo of one potato leaf",
        help="Allow camera access in your browser, then capture the leaf.",
    )

if image_file is not None:
    try:
        img = Image.open(BytesIO(image_file.getvalue())).convert("RGB")
        st.image(img, caption="Selected potato leaf image", width=250)

        with st.spinner("Checking the image..."):
            result = potato.diagnose(img)

        st.subheader(result["disease"])

        if result["disease"] != "Not a potato leaf":
            st.write(f'**Confidence:** {result["confidence"]}%')
            st.write(
                f'**Estimated damage:** {result["damage"]}%  |  '
                f'**Severity:** {result["severity"]}'
            )
            st.image(
                overlay(img),
                caption="Segmentation overlay (suspected diseased regions in red)",
                width=250,
            )

        st.info(result["advice"])

    except (UnidentifiedImageError, OSError, ValueError) as exc:
        st.error(
            "Could not read or process this image. Please try another JPG or PNG photo. "
            f"Details: {exc}"
        )
    except Exception as exc:
        st.error(
            "The image could not be diagnosed. Check that model.joblib and gate.joblib "
            f"are in the same folder as app.py. Details: {exc}"
        )

st.caption(
    "A student project, not a replacement for an agriculture expert. "
    "Camera access depends on browser permission and a supported secure connection."
)
