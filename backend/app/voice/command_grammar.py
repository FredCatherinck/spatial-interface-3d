# Fixed command grammar: phrase (as Vosk should hear it) -> stable command id.
# Kept as a flat phrase->id map (not raw text) so the frontend dispatches on
# ids that won't change if we tweak wording later.

COMMAND_PHRASES: dict[str, str] = {
    "abrir navegador": "abrir_navegador",
    "abrir modelo 3d": "abrir_modelo_3d",
    "girar objeto": "girar_objeto",
    "aumentar modelo": "aumentar_modelo",
    "fechar janela": "fechar_janela",
    "voltar": "voltar",
}


def grammar_phrases() -> list[str]:
    """Phrase list passed to Vosk as a constrained recognition grammar."""
    return [*COMMAND_PHRASES.keys(), "[unk]"]


def match_command(recognized_text: str) -> str | None:
    return COMMAND_PHRASES.get(recognized_text.strip().lower())
