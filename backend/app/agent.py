import os
import re
from typing import List

import requests


class AnswerAgent:
    def __init__(self, openai_api_key: str = ""):
        self.ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.ollama_model = os.getenv("OLLAMA_MODEL", "qwen3:4b-instruct")

    def _not_found(self) -> str:
        return "I could not find this in the uploaded organizational knowledge base."

    def _clean_contexts(self, contexts: List[str]) -> List[str]:
        return [context.strip() for context in contexts if context and context.strip()]

    def _remove_thinking(self, text: str) -> str:
        text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
        return text.strip()

    def _ollama_answer(self, question: str, contexts: List[str]) -> str:
        context_text = "\n\n---\n\n".join(contexts[:5])

        prompt = f"""
You are the Organizational Knowledge Agent for GrantOS AI.

Answer the user's question using ONLY the provided context.

Rules:
- Do not copy the document verbatim.
- Synthesize a clear natural-language answer.
- Directly answer the question.
- Keep the answer under 250 words.
- Use bullet points only when helpful.
- Do not hallucinate.
- If the context does not contain the answer, reply exactly:
{self._not_found()}

Context:
{context_text}

Question:
{question}

Answer:
""".strip()

        response = requests.post(
            f"{self.ollama_base_url}/api/generate",
            json={
                "model": self.ollama_model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.2,
                    "top_p": 0.9,
                },
            },
            timeout=120,
        )

        response.raise_for_status()

        answer = response.json().get("response", "").strip()
        answer = self._remove_thinking(answer)

        return answer or self._extractive_summary(question, contexts)

    def _extractive_summary(self, question: str, contexts: List[str]) -> str:
        clean_contexts = self._clean_contexts(contexts)

        if not clean_contexts:
            return self._not_found()

        question_words = {
            word.lower()
            for word in re.findall(r"\b[a-zA-Z]{4,}\b", question)
        }

        combined_text = " ".join(clean_contexts[:3])
        sentences = re.split(r"(?<=[.!?])\s+", combined_text)

        scored_sentences = []

        for sentence in sentences:
            sentence = sentence.strip()

            if len(sentence) < 40:
                continue

            sentence_words = set(
                re.findall(r"\b[a-zA-Z]{4,}\b", sentence.lower())
            )

            score = len(question_words.intersection(sentence_words))
            scored_sentences.append((score, sentence))

        scored_sentences.sort(key=lambda item: item[0], reverse=True)

        selected_sentences = [
            sentence for score, sentence in scored_sentences[:5] if score > 0
        ]

        if not selected_sentences:
            selected_sentences = [s.strip() for s in sentences[:4] if s.strip()]

        answer = " ".join(selected_sentences)
        answer = re.sub(r"\s+", " ", answer).strip()

        if len(answer) > 1200:
            answer = answer[:1200].rsplit(" ", 1)[0] + "..."

        return answer or self._not_found()

    def answer_question(self, question: str, contexts: List[str]) -> str:
        clean_contexts = self._clean_contexts(contexts)

        if not clean_contexts:
            return self._not_found()

        try:
            return self._ollama_answer(question, clean_contexts)
        except Exception:
            return self._extractive_summary(question, clean_contexts)