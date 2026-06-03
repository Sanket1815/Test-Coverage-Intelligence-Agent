"""STEP 4 — Write targeted tests for each analysed item."""

import structlog

from src.generators import WRITER_MAP, BaseTestWriter
from src.models.scan_result import PriorityItem
from src.utils.language_detector import detect_language, detect_test_framework
from src.utils.syntax_checker import check_syntax

log = structlog.get_logger(__name__)


async def write_targeted_tests(enriched_items: list[dict]) -> list[dict]:
    """Generate test code for each enriched item. Return list of written files."""
    log.info("step4.started", items=len(enriched_items))
    written: list[dict] = []

    for ctx in enriched_items:
        item: PriorityItem = ctx["item"]
        language = detect_language(item.file)
        framework = detect_test_framework(language)
        writer_cls: type[BaseTestWriter] | None = WRITER_MAP.get(language)

        if writer_cls is None:
            log.warning("step4.no_writer", language=language, file=item.file)
            continue

        writer = writer_cls()
        test_code = writer.generate(
            file_path=item.file,
            function_name=item.function,
            source_code=ctx["source_code"],
            stack_trace=ctx["stack_trace"],
            missing_scenario=ctx["missing_scenario"],
            prod_errors=item.prod_errors_30d,
            error_type=item.error_type,
        )

        ok, error = check_syntax(test_code, language)
        if not ok:
            log.error("step4.syntax_error", file=item.file, error=error)
            fixed = writer.fix_syntax(test_code, error)
            ok2, _ = check_syntax(fixed, language)
            if not ok2:
                log.error("step4.syntax_fix_failed", file=item.file)
                continue
            test_code = fixed

        test_file_path = writer.test_file_path(item.file)
        written.append(
            {
                "item": item,
                "test_code": test_code,
                "test_file_path": test_file_path,
                "language": language,
                "framework": framework,
            }
        )
        item.test_written = True

    log.info("step4.complete", tests_written=len(written))
    return written
