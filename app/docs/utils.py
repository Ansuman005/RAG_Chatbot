def extract_text_from_doc(document):
    """Extract text content from Google Doc"""
    text = []
    for element in document.get('body', {}).get('content', []):
        if 'paragraph' in element:
            for para_element in element['paragraph']['elements']:
                if 'textRun' in para_element:
                    text.append(para_element['textRun']['content'])
    return ''.join(text)
