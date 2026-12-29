"""Indexe les documents de data/docs (PDF, MD, TXT) dans Chroma."""
from functools import lru_cache

from langchain_core.documents import Document

from src.config import CHROMA_DIR, DOCS_DIR


@lru_cache
def get_store():
    from langchain_chroma import Chroma
    from langchain_huggingface import HuggingFaceEmbeddings
    emb = HuggingFaceEmbeddings(
        model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
    return Chroma(collection_name="docs", embedding_function=emb,
                  persist_directory=str(CHROMA_DIR))


def load_documents():
    docs = []
    for path in sorted(DOCS_DIR.rglob("*")):
        if path.suffix.lower() == ".pdf":
            from pypdf import PdfReader
            for i, page in enumerate(PdfReader(path).pages, 1):
                docs.append(Document(page_content=page.extract_text() or "",
                                     metadata={"source": path.name, "page": i}))
        elif path.suffix.lower() in (".md", ".txt"):
            docs.append(Document(page_content=path.read_text(encoding="utf-8"),
                                 metadata={"source": path.name, "page": 1}))
    return docs


def main():
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    chunks = RecursiveCharacterTextSplitter(
        chunk_size=800, chunk_overlap=120).split_documents(load_documents())
    if not chunks:
        raise SystemExit("Aucun texte trouvé dans data/docs")
    store = get_store()
    store.reset_collection()
    store.add_documents(chunks)
    print(len(chunks), "chunks indexés")


if __name__ == "__main__":
    main()
