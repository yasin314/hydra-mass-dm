"""Ultra-high-speed batch processor with pipeline."""

import asyncio
from typing import Callable, List, TypeVar, Any, Tuple, Optional

T = TypeVar('T')


class BatchProcessor:
    """High-performance batch processor with pipelining."""

    def __init__(self, batch_size: int = 100, max_concurrency: int = 50) -> None:
        self.batch_size = batch_size
        self.max_concurrency = max_concurrency

    async def process_parallel(
        self,
        items: List[T],
        processor: Callable,
        on_error: Optional[Callable] = None,
    ) -> Tuple[List[Any], int]:
        """Process items in parallel with semaphore."""
        semaphore = asyncio.Semaphore(self.max_concurrency)
        results = []
        errors = 0

        async def process_with_limit(item: T) -> Any:
            async with semaphore:
                try:
                    if asyncio.iscoroutinefunction(processor):
                        return await processor(item)
                    return processor(item)
                except Exception as e:
                    nonlocal errors
                    errors += 1
                    if on_error:
                        if asyncio.iscoroutinefunction(on_error):
                            await on_error(item, e)
                        else:
                            on_error(item, e)
                    return None

        tasks = [process_with_limit(item) for item in items]
        results = await asyncio.gather(*tasks, return_exceptions=False)
        return results, errors


batch_processor = BatchProcessor(batch_size=100, max_concurrency=50)
