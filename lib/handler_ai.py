import os
from abc import ABC, abstractmethod
from typing import TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


class AIHandler(ABC):
    def __init__(self, model: str):
        self.model = model

    @abstractmethod
    def generate_structured(
        self,
        *,
        system: str,
        user: str,
        output_model: type[T],
        effort: str = "medium",
        max_tokens: int = 16000,
        verbose: bool = False,
    ) -> T:
        """Appelle le LLM et retourne une instance validée de output_model."""


class AnthropicHandler(AIHandler):
    def generate_structured(
        self,
        *,
        system: str,
        user: str,
        output_model: type[T],
        effort: str = "medium",
        max_tokens: int = 16000,
        verbose: bool = False,
    ) -> T:
        import anthropic

        client = anthropic.Anthropic()
        response = client.messages.parse(
            model=self.model,
            max_tokens=max_tokens,
            output_config={"effort": effort},
            system=system,
            messages=[{"role": "user", "content": user}],
            output_format=output_model,
        )
        if verbose:
            print(f"[AnthropicHandler:{self.model}] usage: {response.usage}")
        return response.parsed_output


class OpenAIHandler(AIHandler):
    _REASONING_PREFIXES = ("o1", "o3", "o4", "o5")

    def __init__(self, model: str):
        try:
            import openai
        except ImportError as e:
            raise ImportError(
                "Le SDK 'openai' n'est pas installé. Installez-le avec `pip install openai` "
                "pour utiliser --provider openai."
            ) from e
        self._openai = openai
        super().__init__(model)

    def generate_structured(
        self,
        *,
        system: str,
        user: str,
        output_model: type[T],
        effort: str = "medium",
        max_tokens: int = 16000,
        verbose: bool = False,
    ) -> T:
        client = self._openai.OpenAI()
        kwargs = dict(
            model=self.model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            response_format=output_model,
            max_tokens=max_tokens,
        )
        if self.model.startswith(self._REASONING_PREFIXES):
            # "effort" n'a de sens que pour les modèles de raisonnement (o-series) ;
            # sinon on l'ignore silencieusement, jamais d'erreur bloquante.
            kwargs.pop("max_tokens", None)
            kwargs["reasoning_effort"] = effort
        response = client.beta.chat.completions.parse(**kwargs)
        if verbose:
            print(f"[OpenAIHandler:{self.model}] usage: {response.usage}")
        return response.choices[0].message.parsed


_PROVIDERS: dict[str, type[AIHandler]] = {
    "anthropic": AnthropicHandler,
    "openai": OpenAIHandler,
}
_DEFAULT_MODELS: dict[str, str] = {
    "anthropic": "claude-sonnet-5",
    "openai": "gpt-4.1",
}


def get_handler(provider: str | None = None, model: str | None = None) -> AIHandler:
    provider = (provider or os.environ.get("AI_PROVIDER") or "anthropic").lower()
    if provider not in _PROVIDERS:
        raise ValueError(
            f"Provider inconnu : {provider!r} (supportés : {', '.join(_PROVIDERS)})"
        )
    model = model or os.environ.get("AI_MODEL") or _DEFAULT_MODELS[provider]
    return _PROVIDERS[provider](model)
