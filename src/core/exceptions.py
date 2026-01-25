"""
Custom Exceptions
Production-level exception hierarchy for proper error handling

This module provides:
- Clear exception hierarchy
- Descriptive error messages
- Error codes for debugging
- Context preservation for tracing issues
"""


class AIPersonaError(Exception):
    """
    Base exception for all AIpersona errors

    All custom exceptions should inherit from this class.
    This allows catching all AIpersona-specific errors with a single except clause.

    Attributes:
        message: Human-readable error message
        error_code: Machine-readable error code for debugging
        context: Additional context for debugging
    """

    def __init__(self, message: str, error_code: str = None, **context):
        self.message = message
        self.error_code = error_code or self.__class__.__name__
        self.context = context
        super().__init__(self.message)

    def __str__(self):
        parts = [f"[{self.error_code}] {self.message}"]
        if self.context:
            context_str = ", ".join(f"{k}={v}" for k, v in self.context.items())
            parts.append(f"Context: {context_str}")
        return " | ".join(parts)


# Configuration Errors
class ConfigurationError(AIPersonaError):
    """Configuration-related errors"""
    pass


class InvalidConfigError(ConfigurationError):
    """Invalid configuration values"""
    pass


class MissingConfigError(ConfigurationError):
    """Required configuration missing"""
    pass


# Persona Generation Errors
class PersonaGenerationError(AIPersonaError):
    """Persona generation errors"""
    pass


class InvalidPersonaDataError(PersonaGenerationError):
    """Invalid persona data"""
    pass


class PersonaDuplicateError(PersonaGenerationError):
    """Duplicate persona fingerprint"""
    pass


class PersonaValidationError(PersonaGenerationError):
    """Persona validation failed"""
    pass


# Market Simulation Errors
class MarketSimulationError(AIPersonaError):
    """Market simulation errors"""
    pass


class InsufficientPersonasError(MarketSimulationError):
    """Not enough personas for market simulation"""
    pass


class InvalidRoundsError(MarketSimulationError):
    """Invalid number of market rounds"""
    pass


class ConvergenceError(MarketSimulationError):
    """Market failed to converge"""
    pass


# OPS Export Errors
class OPSExportError(AIPersonaError):
    """OPS export errors"""
    pass


class OPSValidationError(OPSExportError):
    """OPS format validation failed"""
    pass


class OPSVersionError(OPSExportError):
    """Unsupported OPS version"""
    pass


# Data Errors
class DataError(AIPersonaError):
    """Data-related errors"""
    pass


class FileNotFoundError(DataError):
    """Required file not found"""
    pass


class FileCorruptedError(DataError):
    """File data is corrupted"""
    pass


class DataValidationError(DataError):
    """Data validation failed"""
    pass


# Security Errors
class SecurityError(AIPersonaError):
    """Security-related errors"""
    pass


class EncryptionError(SecurityError):
    """Encryption operation failed"""
    pass


class DecryptionError(SecurityError):
    """Decryption operation failed"""
    pass


class AuditLogError(SecurityError):
    """Audit log operation failed"""
    pass


class UnauthorizedError(SecurityError):
    """Unauthorized access attempt"""
    pass


# API Errors (for future use)
class APIError(AIPersonaError):
    """API-related errors"""
    pass


class RateLimitError(APIError):
    """Rate limit exceeded"""
    pass


class AuthenticationError(APIError):
    """Authentication failed"""
    pass


class InvalidRequestError(APIError):
    """Invalid API request"""
    pass


# Utility Functions
def handle_error(
    error: Exception,
    logger,
    operation: str,
    fatal: bool = False,
    **context
) -> None:
    """
    Standardized error handling

    Args:
        error: The exception to handle
        logger: Logger instance
        operation: Operation that failed (e.g., "persona_generation")
        fatal: Whether to re-raise the error
        **context: Additional context for debugging

    Usage:
        try:
            generate_persona()
        except Exception as e:
            handle_error(
                e, logger, "persona_generation",
                persona_id="IN-PER-000123",
                fatal=True
            )
    """
    error_type = type(error).__name__

    # Build error message
    if isinstance(error, AIPersonaError):
        message = str(error)
    else:
        message = f"[{error_type}] {str(error)}"

    # Add context
    if context:
        context_str = ", ".join(f"{k}={v}" for k, v in context.items())
        message += f" | Context: {context_str}"

    # Log error
    logger.error(
        f"Operation failed: {operation} | {message}",
        exc_info=True,
        extra={"operation": operation, **context}
    )

    # Re-raise if fatal
    if fatal:
        raise
