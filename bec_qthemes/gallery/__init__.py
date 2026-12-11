"""Widget gallery showcasing every styled widget family under the current theme.

Run interactively::

    bec-qthemes-gallery            # or: python -m bec_qthemes.gallery

Screenshot mode (offscreen-friendly, for visual regression checks)::

    bec-qthemes-gallery --screenshot-dir shots --themes dark,light
"""

from bec_qthemes.gallery.app import GalleryWindow, main

__all__ = ["GalleryWindow", "main"]
