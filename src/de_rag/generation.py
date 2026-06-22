from __future__ import annotations

from abc import ABC, abstractmethod

from de_rag.models import RetrievalResult


class AnswerGenerator(ABC):
    @abstractmethod
    def generate(self, question: str, contexts: list[RetrievalResult]) -> str:
        raise NotImplementedError


class LocalExtractiveAnswerGenerator(AnswerGenerator):
    def generate(self, question: str, contexts: list[RetrievalResult]) -> str:
        if not contexts:
            return "I do not know because no relevant context was retrieved."
        lines = ["Based on the retrieved data engineering knowledge base:"]
        for index, result in enumerate(contexts[:3], start=1):
            summary = first_sentence(result.chunk.text)
            lines.append(f"- {summary} [source {index}]")
        lines.append("Use the cited runbook/schema/DQ sources before making a production change.")
        return "\n".join(lines)


class OpenAIAnswerGenerator(AnswerGenerator):
    def __init__(self, model: str):
        from openai import OpenAI

        self.model = model
        self.client = OpenAI()

    def generate(self, question: str, contexts: list[RetrievalResult]) -> str:
        context_text = "\n\n".join(
            f"[source {index}] title={item.chunk.title}; section={item.chunk.section}\n{item.chunk.text}"
            for index, item in enumerate(contexts, start=1)
        )
        response = self.client.responses.create(
            model=self.model,
            instructions=(
                "You are a data engineering RAG assistant. Answer only from the supplied context. "
                "If the context is insufficient, say what is missing. Cite sources as [source N]. "
                "Be operationally precise: mention pipeline names, owners, checks, and next actions when present."
            ),
            input=f"Question: {question}\n\nContext:\n{context_text}",
        )
        return response.output_text


def create_answer_generator(provider: str, model: str) -> AnswerGenerator:
    if provider == "local":
        return LocalExtractiveAnswerGenerator()
    if provider == "openai":
        return OpenAIAnswerGenerator(model=model)
    raise ValueError(f"Unsupported answer generator provider: {provider}")


def first_sentence(text: str) -> str:
    compact = " ".join(text.split())
    for delimiter in [". ", "\n"]:
        if delimiter in compact:
            return compact.split(delimiter)[0].strip() + "."
    return compact[:240]
