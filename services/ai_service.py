"""
Modular AI Service layer for PakTrip AI.
Provides an abstract AIProvider interface and a concrete GeminiAIProvider
using the official `google-genai` SDK with function/tool calling support.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Callable, Dict, List, Optional

from config import settings


class AIProvider(ABC):
    """Abstract interface so LLM providers can be swapped without changing agent logic."""

    @abstractmethod
    def is_available(self) -> bool:
        """Return True if the provider is configured and ready for API calls."""

    @abstractmethod
    def run_tool_loop(
        self,
        system_prompt: str,
        user_message: str,
        history: List[Dict[str, str]],
        tool_declarations: List[Dict[str, Any]],
        tool_executor: Callable[[str, Dict[str, Any]], Dict[str, Any]],
        max_steps: int = 8,
    ) -> Dict[str, Any]:
        """Execute a multi-step reasoning + tool-calling loop."""


class GeminiAIProvider(AIProvider):
    """Gemini API provider implemented via the `google-genai` Python SDK."""

    def __init__(self, api_key: Optional[str] = None, model_name: Optional[str] = None):
        self.api_key = (api_key if api_key is not None else settings.GEMINI_API_KEY).strip()
        self.model_name = (model_name or settings.GEMINI_MODEL).strip() or "gemini-2.5-flash"
        self._client = None

    def is_available(self) -> bool:
        return bool(self.api_key and self.api_key != "your_gemini_api_key_here")

    def _get_client(self):
        if self._client is None:
            from google import genai  # Lazy import so offline tests work cleanly

            self._client = genai.Client(api_key=self.api_key)
        return self._client

    def run_tool_loop(
        self,
        system_prompt: str,
        user_message: str,
        history: List[Dict[str, str]],
        tool_declarations: List[Dict[str, Any]],
        tool_executor: Callable[[str, Dict[str, Any]], Dict[str, Any]],
        max_steps: int = 8,
    ) -> Dict[str, Any]:
        """
        Execute an explicit function-calling loop with Gemini:
        1. Send conversation context, system instruction, and tool schemas.
        2. While Gemini emits function calls (up to max_steps):
           - Run each requested Python tool via `tool_executor`.
           - Record actual tool name, args, and output in `tool_trace`.
           - Append FunctionResponse parts and call Gemini again.
        3. Return final natural-language answer plus `tool_trace`.
        """
        if not self.is_available():
            return {
                "success": False,
                "error": "GEMINI_API_KEY is not configured.",
                "text": "",
                "tool_trace": [],
                "provider": "Gemini (Unavailable)",
            }

        try:
            from google.genai import types

            client = self._get_client()

            # Build Gemini FunctionDeclaration list from neutral JSON schemas
            declarations = [
                types.FunctionDeclaration(
                    name=decl["name"],
                    description=decl["description"],
                    parameters_json_schema=decl["parameters"],
                )
                for decl in tool_declarations
            ]
            gemini_tools = [types.Tool(function_declarations=declarations)]

            contents: List[types.Content] = []
            for turn in history[-10:]:
                role = "user" if turn.get("role") == "user" else "model"
                text = turn.get("content", "")
                if text:
                    contents.append(
                        types.Content(role=role, parts=[types.Part.from_text(text=text)])
                    )
            contents.append(
                types.Content(role="user", parts=[types.Part.from_text(text=user_message)])
            )

            tool_trace: List[Dict[str, Any]] = []
            config = types.GenerateContentConfig(
                system_instruction=system_prompt,
                tools=gemini_tools,
                temperature=0.4,
            )

            final_text = ""
            for step in range(max_steps):
                response = client.models.generate_content(
                    model=self.model_name,
                    contents=contents,
                    config=config,
                )

                function_calls = getattr(response, "function_calls", None) or []
                if not function_calls:
                    final_text = (getattr(response, "text", None) or "").strip()
                    break

                # Append the model's function-call turn
                if response.candidates and response.candidates[0].content:
                    contents.append(response.candidates[0].content)

                response_parts = []
                for fc in function_calls:
                    fn_name = fc.name
                    fn_args = dict(fc.args) if fc.args else {}
                    tool_output = tool_executor(fn_name, fn_args)
                    tool_trace.append(
                        {
                            "step": step + 1,
                            "tool": fn_name,
                            "arguments": fn_args,
                            "result": tool_output,
                        }
                    )
                    response_parts.append(
                        types.Part.from_function_response(
                            name=fn_name,
                            response={"result": tool_output},
                        )
                    )

                contents.append(types.Content(role="user", parts=response_parts))
            else:
                final_text = (
                    "I completed multiple planning tool steps. Please review the generated details "
                    "or ask a follow-up question to refine your Pakistan trip."
                )

            return {
                "success": True,
                "error": None,
                "text": final_text,
                "tool_trace": tool_trace,
                "provider": f"Gemini ({self.model_name})",
            }

        except Exception as exc:
            return {
                "success": False,
                "error": str(exc),
                "text": "",
                "tool_trace": [],
                "provider": f"Gemini ({self.model_name}) - Error",
            }


def get_ai_provider() -> AIProvider:
    """Factory returning the configured AIProvider implementation."""
    return GeminiAIProvider()
