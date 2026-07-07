"""Command response templates with formatting."""


class StatsFormatter:
    """Format operation statistics."""

    @staticmethod
    def format_mass_op(title: str, success: int, failed: int, elapsed: float) -> str:
        """Format mass operation stats."""
        rate = success / max(elapsed, 0.01)
        return f"""✅ **{title}**
📤 Success: **{success}**
❌ Failed: **{failed}**
⏱️ Time: **{elapsed:.2f}s**
📊 Rate: **{rate:.0f}/s**
        """

    @staticmethod
    def format_error(title: str, error: str) -> str:
        """Format error message."""
        return f"❌ **{title}**\n```{error[:500]}```"

    @staticmethod
    def format_info(title: str, info_dict: dict) -> str:
        """Format info message."""
        lines = [f"**{k}:** `{v}`" for k, v in info_dict.items()]
        return f"ℹ️ **{title}**\n" + "\n".join(lines)
