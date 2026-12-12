"""Hybrid local knowledge base: Sparse BM25 + Dense embeddings (RRF) over .txt, .md, and .pdf with persistent cache."""
import glob, json, math, os, re
from .memory import cosine, tokens

try:
    from pypdf import PdfReader
except Exception:
    PdfReader = None


def _chunk_pdf_text(text, max_chars=420):
    clean = re.sub(r"\s+", " ", text or "").strip()
    if len(clean) <= 20:
        return []
    sentences = re.split(r"(?<=[.!?])\s+", clean)
    chunks, cur = [], ""
    for s in sentences:
        if len(cur) + len(s) + 1 <= max_chars:
            cur = (cur + " " + s).strip()
        else:
            if len(cur) > 20:
                chunks.append(cur)
            cur = s[:max_chars]
    if len(cur) > 20:
        chunks.append(cur)
    return chunks


class Knowledge:
    def __init__(self, folder="data", embed=None, cache_path=None):
        self.folder = folder
        self.embed = embed
        self.cache_path = cache_path if cache_path is not None else os.path.join(folder, "kb_cache.json")
        self.reload()

    def _file_sig(self, path):
        st = os.stat(path)
        return f"{st.st_size}:{int(st.st_mtime_ns)}"

    def _read_chunks(self, path):
        ext = os.path.splitext(path)[1].lower()
        if ext == ".pdf":
            if not PdfReader:
                return []
            out = []
            try:
                reader = PdfReader(path)
                for page_idx, page in enumerate(reader.pages, 1):
                    for c in _chunk_pdf_text(page.extract_text() or ""):
                        out.append(f"(p.{page_idx}) {c}")
            except Exception:
                return []
            return out
        with open(path, encoding="utf-8", errors="ignore") as f:
            return [line.strip() for line in re.split(r"\n+", f.read()) if len(line.strip()) > 20]

    def _load_cache(self):
        if not self.cache_path or not os.path.exists(self.cache_path):
            return {}
        try:
            with open(self.cache_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    def _save_cache(self, cache):
        if not self.cache_path:
            return
        try:
            d = os.path.dirname(self.cache_path)
            if d:
                os.makedirs(d, exist_ok=True)
            with open(self.cache_path, "w", encoding="utf-8") as f:
                json.dump(cache, f)
        except Exception:
            pass

    def reload(self):
        self.chunks, self.sources, self.toks, self.vecs, self._file_sigs = [], [], [], [], {}
        cache = self._load_cache()
        paths = sorted(
            glob.glob(os.path.join(self.folder, "*.txt"))
            + glob.glob(os.path.join(self.folder, "*.md"))
            + glob.glob(os.path.join(self.folder, "*.pdf"))
        )
        for path in paths:
            fname = os.path.basename(path)
            sig = self._file_sig(path)
            self._file_sigs[fname] = sig
            cached = cache.get(fname)
            if cached and cached.get("sig") == sig:
                file_chunks = cached.get("chunks", [])
                file_vecs = cached.get("vecs") or [None] * len(file_chunks)
            else:
                file_chunks = self._read_chunks(path)
                file_vecs = [None] * len(file_chunks)
            for chunk, vec in zip(file_chunks, file_vecs):
                self.chunks.append(chunk)
                self.sources.append(fname)
                self.toks.append(tokens(chunk))
                self.vecs.append(vec)

        n = len(self.chunks)
        self.avgdl = (sum(len(t) for t in self.toks) / n) if n else 1
        self.df = {}
        for t in self.toks:
            for w in set(t):
                self.df[w] = self.df.get(w, 0) + 1

    def _ensure_vecs(self):
        if not self.embed or not self.chunks:
            return False
        dirty = False
        for i, (chunk, vec) in enumerate(zip(self.chunks, self.vecs)):
            if vec is None:
                v = self.embed(chunk)
                if not v:
                    return any(x is not None for x in self.vecs)
                self.vecs[i] = v
                dirty = True
        if dirty:
            grouped = {}
            for chunk, src, vec in zip(self.chunks, self.sources, self.vecs):
                entry = grouped.setdefault(src, {"sig": self._file_sigs.get(src, ""), "chunks": [], "vecs": []})
                entry["chunks"].append(chunk)
                entry["vecs"].append(vec)
            self._save_cache(grouped)
        return True

    def _bm25_ranked(self, query, min_score=1.5):
        q, n, res = tokens(query), len(self.chunks), []
        if not q or not n:
            return res
        for idx, t in enumerate(self.toks):
            score = 0.0
            for w in set(q):
                f = t.count(w)
                if not f:
                    continue
                idf = math.log(1 + (n - self.df[w] + 0.5) / (self.df[w] + 0.5))
                score += idf * f * 2.5 / (f + 1.5 * (0.25 + 0.75 * len(t) / self.avgdl))
            if score >= min_score:
                res.append((score, idx))
        res.sort(reverse=True)
        return [idx for _, idx in res]

    def _dense_ranked(self, query, min_sim=0.45):
        if not self._ensure_vecs():
            return []
        qv = self.embed(query)
        if not qv:
            return []
        res = []
        for idx, vec in enumerate(self.vecs):
            if vec is None:
                continue
            sim = cosine(qv, vec)
            if sim >= min_sim:
                res.append((sim, idx))
        res.sort(reverse=True)
        return [idx for _, idx in res]

    def search(self, query, k=4, min_score=1.5, mode="hybrid"):
        if not self.chunks:
            return []
        if mode == "bm25":
            idxs = self._bm25_ranked(query, min_score=min_score)[:k]
            return [f"[{self.sources[i]}] {self.chunks[i]}" for i in idxs]
        if mode == "dense":
            idxs = self._dense_ranked(query)[:k]
            return [f"[{self.sources[i]}] {self.chunks[i]}" for i in idxs]

        bm25 = self._bm25_ranked(query, min_score=min_score)
        dense = self._dense_ranked(query)
        if not dense:
            idxs = bm25[:k]
        else:
            rrf = {}
            for rank, idx in enumerate(bm25[: max(k * 3, 10)], 1):
                rrf[idx] = rrf.get(idx, 0.0) + 1.0 / (60 + rank)
            for rank, idx in enumerate(dense[: max(k * 3, 10)], 1):
                rrf[idx] = rrf.get(idx, 0.0) + 1.0 / (60 + rank)
            idxs = [idx for idx, _ in sorted(rrf.items(), key=lambda x: x[1], reverse=True)[:k]]
        return [f"[{self.sources[i]}] {self.chunks[i]}" for i in idxs]

    def read_file(self, filename, max_chars=4500):
        """Read full text from a specific file inside data/ for /read summaries."""
        safe = os.path.basename(filename.strip())
        path = os.path.join(self.folder, safe)
        if not os.path.exists(path):
            return None
        ext = os.path.splitext(safe)[1].lower()
        if ext == ".pdf":
            if not PdfReader:
                return None
            try:
                reader = PdfReader(path)
                text = "\n\n".join((p.extract_text() or "").strip() for p in reader.pages)
                return text[:max_chars].strip()
            except Exception:
                return None
        with open(path, encoding="utf-8", errors="ignore") as f:
            return f.read()[:max_chars].strip()
