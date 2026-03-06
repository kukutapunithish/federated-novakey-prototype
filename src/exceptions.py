import sys
import traceback

class NovaKeyException(Exception):
    """Base exception for all NovaKey FL prototype errors with rich context."""
    
    def __init__(self, message: str, original_exc: Exception | None = None):
        self.message = message
        self.original_exc = original_exc
        self.file_name = None
        self.line_number = None
        self.full_traceback = None
        
        if original_exc is not None:
            self.full_traceback = ''.join(
                traceback.format_exception(
                    type(original_exc),
                    original_exc,
                    original_exc.__traceback__
                )
            )
            # Extract location of where the exception was raised
            tb = original_exc.__traceback__
            while tb.tb_next:
                tb = tb.tb_next
            self.file_name = tb.tb_frame.f_code.co_filename
            self.line_number = tb.tb_lineno
        
        super().__init__(self.get_detailed_message())

    def get_detailed_message(self) -> str:
        parts = [self.message]
        
        if self.file_name and self.line_number:
            parts.append(
                f"Location: {self.file_name}:{self.line_number}"
            )
            
        if self.original_exc:
            parts.append(f"Original exception: {type(self.original_exc).__name__}")
            parts.append(f"Original message: {str(self.original_exc)}")
            
        if self.full_traceback:
            parts.append("\nTraceback (most recent call last):")
            parts.append(self.full_traceback.strip())
            
        return "\n".join(parts)

    def __str__(self) -> str:
        return self.get_detailed_message()

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self.message!r})"