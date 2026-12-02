def split_pages_into_chunks(pages,chunk_size = 1000,overlap = 150):
    chunk = []
    chunk_id = 1
    
    for page in pages:
        text = page['text']
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            chunk_text = text[start:end].strip()
            
            if chunk_text:
                chunk.append({
                    'chunk_id':chunk_id,
                    'page': page['page'],
                    'text': chunk_text
                })
                
                chunk_id + 1
            
            start += chunk_size - overlap
            
    return chunk