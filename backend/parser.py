from docling.document_converter import DocumentConverter
from pathlib import Path

import re

def parse_with_docling(tmp_path):
    converter = DocumentConverter()
    result = converter.convert(Path(tmp_path))
    text = result.document.export_to_dict()
    text=text["texts"]
    for i in range(len(text)):
        text[i]=text[i]["text"]
    return text
